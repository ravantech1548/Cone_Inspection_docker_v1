import io
import os
import time
from contextlib import asynccontextmanager
from typing import Dict, Any, Optional

from fastapi import FastAPI, HTTPException, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from ultralytics import YOLO
from PIL import Image # Required for reading uploaded bytes
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- Configuration & Global State ---
MODEL_PATH = os.getenv("MODEL_PATH", "./models/best.pt")
ml_models = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    if not os.path.exists(MODEL_PATH):
        print(f"⚠️  Model not found at {MODEL_PATH}")
    else:
        print(f"🔄 Loading model from {MODEL_PATH}...")
        ml_models["yolo"] = YOLO(MODEL_PATH)
        print(f"✓ Model loaded successfully.")
    yield
    ml_models.clear()

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok", "service": "textile-cone-inspector"}

@app.post("/api/classify")
async def classify(
    # CHANGE: We now accept a FILE, not a JSON string
    file: UploadFile = File(...), 
    confidence_threshold: float = Form(0.3)
):
    if "yolo" not in ml_models:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        # 1. Read the raw bytes from the uploaded file
        contents = await file.read()
        
        # 2. Convert bytes to an Image object (YOLO can read this directly)
        image = Image.open(io.BytesIO(contents))
        
        start_time = time.time()
        
        # 3. Run inference on the Image object
        results = ml_models["yolo"].predict(
            source=image, 
            conf=confidence_threshold, 
            verbose=False
        )
        end_time = time.time()
        inference_time_ms = int((end_time - start_time) * 1000)

        if not results or results[0].probs is None:
            return {
                "predicted_class": None,
                "confidence": 0.0,
                "inference_time_ms": inference_time_ms
            }

        result = results[0]
        top1_index = result.probs.top1
        confidence = float(result.probs.top1conf.item())
        predicted_class = ml_models["yolo"].names[top1_index]

        # Get all class probabilities
        all_classes = {}
        for i, prob in enumerate(result.probs.data):
            class_name = ml_models["yolo"].names[i]
            all_classes[class_name] = float(prob.item())

        print(f"[INFERENCE] File: {file.filename} -> {predicted_class} ({confidence:.2%})")

        return {
            "filename": file.filename,
            "predicted_class": predicted_class,
            "confidence": confidence,
            "inference_time_ms": inference_time_ms,
            "all_classes": all_classes
        }

    except Exception as e:
        print(f"Error during inference: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    # Using simple HTTP for now to avoid SSL errors
    uvicorn.run("main:app", host="0.0.0.0", port=5001, reload=False)