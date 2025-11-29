import os
import time
from contextlib import asynccontextmanager
from typing import Dict, Any, Optional

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from ultralytics import YOLO
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- Configuration & Global State ---
MODEL_PATH = os.getenv("MODEL_PATH", "./models/best.pt")
# We store the model in a global dictionary to access it across endpoints
ml_models = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    Loads the YOLO model when the API starts.
    """
    if not os.path.exists(MODEL_PATH):
        # In FastAPI, startup errors will crash the container immediately (fail fast)
        # which is better than failing on the first request.
        print(f"⚠️  Model not found at {MODEL_PATH}")
    else:
        print(f"🔄 Loading model from {MODEL_PATH}...")
        ml_models["yolo"] = YOLO(MODEL_PATH)
        print(f"✓ Model loaded successfully. Classes: {list(ml_models['yolo'].names.values())}")
    
    yield
    
    # Clean up resources if needed (not required for YOLO)
    ml_models.clear()

app = FastAPI(
    title="Textile Cone Inspector",
    description="YOLOv8 Inference Service",
    version="1.0.0",
    lifespan=lifespan
)

# --- CORS Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Data Models ---
class InferenceRequest(BaseModel):
    image_path: str = Field(..., description="Path to the image file (relative to project root or absolute)")
    confidence_threshold: float = Field(
        default=float(os.getenv('DEFAULT_CONFIDENCE_THRESHOLD', '0.3')),
        ge=0.0, 
        le=1.0, 
        description="Confidence threshold for detections"
    )

class ClassProbability(BaseModel):
    class_name: str
    probability: float

class InferenceResponse(BaseModel):
    predicted_class: Optional[str]
    confidence: float
    inference_time_ms: int
    model_version: str
    all_classes: Dict[str, float]

# --- Helper Functions ---
def resolve_image_path(image_path: str) -> str:
    """Resolves the image path logic from the original script."""
    print(f"[INFERENCE] Original path: {image_path}")

    if os.path.isabs(image_path) and os.path.exists(image_path):
        print(f"[INFERENCE] Using absolute path: {image_path}")
        return image_path
    
    # Path is relative or doesn't exist
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)  # Go up one level (matches original logic)
    
    # If using Docker, we might be inside /app, so strict relative paths are often safer
    # Check if the path is relative to the CURRENT working directory first
    if os.path.exists(image_path):
         return os.path.abspath(image_path)

    resolved_path = os.path.join(project_root, image_path)
    print(f"[INFERENCE] Resolved path: {resolved_path}")
    return resolved_path

# --- Endpoints ---

@app.get("/health")
async def health():
    return {"status": "ok", "service": "textile-cone-inspector"}

@app.get("/api/model-info")
async def model_info():
    if "yolo" not in ml_models:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    model = ml_models["yolo"]
    return {
        "model_path": MODEL_PATH,
        "model_type": "YOLOv8 Classification",
        "classes": list(model.names.values()),
        "num_classes": len(model.names),
        "class_mapping": {str(k): v for k, v in model.names.items()}
    }

@app.post("/api/classify", response_model=InferenceResponse)
async def classify(request: InferenceRequest):
    if "yolo" not in ml_models:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    # Resolve path
    final_path = resolve_image_path(request.image_path)
    
    if not os.path.exists(final_path):
        raise HTTPException(
            status_code=404, 
            detail=f"Image not found at: {final_path}"
        )

    model = ml_models["yolo"]
    
    try:
        start_time = time.time()
        # Run inference (YOLO call is blocking, so it runs in main thread)
        results = model.predict(
            source=final_path, 
            conf=request.confidence_threshold, 
            verbose=False
        )
        end_time = time.time()
        inference_time_ms = int((end_time - start_time) * 1000)

        if not results or results[0].probs is None:
            return InferenceResponse(
                predicted_class=None,
                confidence=0.0,
                inference_time_ms=inference_time_ms,
                model_version="best.pt",
                all_classes={}
            )

        result = results[0]
        top1_index = result.probs.top1
        confidence = float(result.probs.top1conf.item())
        predicted_class = model.names[top1_index]

        # Get all class probabilities
        all_classes = {}
        for i, prob in enumerate(result.probs.data):
            class_name = model.names[i]
            class_prob = float(prob.item())
            all_classes[class_name] = class_prob

        print(f"[INFERENCE] Predicted: {predicted_class} ({confidence:.2%})")

        return InferenceResponse(
            predicted_class=predicted_class,
            confidence=confidence,
            inference_time_ms=inference_time_ms,
            model_version="best.pt",
            all_classes=all_classes
        )

    except Exception as e:
        print(f"Error during inference: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv('PORT', 5001))
    host = os.getenv('HOST', '0.0.0.0')
    use_https = os.getenv('USE_HTTPS', 'true').lower() == 'true'
    
    ssl_config = {}
    if use_https:
        cert_file = os.getenv('TLS_CERT_PATH', './certs/inference-cert.pem')
        key_file = os.getenv('TLS_KEY_PATH', './certs/inference-key.pem')
        
        if os.path.exists(cert_file) and os.path.exists(key_file):
            print(f"✓ HTTPS Enabled using {cert_file}")
            ssl_config = {
                "ssl_keyfile": key_file,
                "ssl_certfile": cert_file
            }
        else:
            print("⚠️ Certificates not found. Falling back to HTTP.")

    uvicorn.run(
        "main:app", 
        host=host, 
        port=port, 
        reload=False,
        **ssl_config
    )