Markdown

# 🔍 YOLOv8 FastAPI Inference Service

A high-performance Dockerized inference service for custom YOLOv8 models. This service exposes a REST API to classify images using FastAPI and runs inside a container with all necessary system dependencies (OpenCV/GL libraries).

## 📂 Project Structure

Ensure your project directory is organized as follows before running:

```text
cone-inspector/
├── models/
│   └── best.pt           # <--- PLACE YOUR TRAINED MODEL HERE
├── images/               # <--- Place test images here
├── certs/                # (Optional) SSL Certificates
├── main.py               # FastAPI Application
├── test_client.py        # Python Client for batch testing
├── requirements.txt      # Python dependencies
├── Dockerfile            # Docker build instructions
├── docker-compose.yml    # Container orchestration
└── README.md             # This file
🚀 Prerequisites
Docker Desktop (Windows/Mac) or Docker Engine (Linux)

Python 3.8+ (Only required if you want to run the client script locally)

🛠️ Setup & Installation
1. Prepare the Model
Create a folder named models and place your trained .pt file inside it.

Required Path: ./models/best.pt

2. Prepare Images
Create a folder named images and add .jpg or .png files you want to test.

Required Path: ./images/

3. Build and Run
Open your terminal in the project root and run:

Bash

docker-compose up --build
Wait until you see the log message:

INFO: Uvicorn running on http://0.0.0.0:5001

📡 API Usage
Interactive Documentation (Swagger UI)
Once the container is running, open your browser to: 👉 http://localhost:5001/docs

You can test endpoints directly from this interface.

Endpoints
Method	Endpoint	Description
GET	/health	Check if service is running
GET	/api/model-info	Get loaded classes and model details
POST	/api/classify	Run inference on an image

Export to Sheets

Example cURL Request
Note: The image_path must be the path inside the container. Since we mounted ./images to /app/images, use images/your_file.jpg.

Bash

curl -X POST "http://localhost:5001/api/classify" \
     -H "Content-Type: application/json" \
     -d '{"image_path": "images/test.jpg", "confidence_threshold": 0.3}'
Response:

JSON

{
  "predicted_class": "Good_Cone",
  "confidence": 0.85,
  "inference_time_ms": 120,
  "model_version": "best.pt",
  "all_classes": {
    "Good_Cone": 0.85,
    "Bad_Cone": 0.15
  }
}
🐍 Using the Python Client
A helper script (test_client.py) is included to batch-test all images in your local images/ folder.

1. Install Client Requirements
The client runs on your host machine, not the container.

Bash

pip install requests
2. Run the Client
Bash

python test_client.py
Sample Output:

Plaintext

🚀 Found 3 images. Starting inference...

IMAGE NAME                | PREDICTION      | CONFIDENCE | TIME (ms) 
----------------------------------------------------------------------
cone_01.jpg               | Good_Cone       | 92.5%      | 110       
cone_02.jpg               | Defect_Tip      | 88.1%      | 105       
unknown.jpg               | No Detection    | 0.0%       | 98        
⚙️ Configuration
You can configure the service by editing the docker-compose.yml environment variables:

Variable	Default	Description
PORT	5001	The internal port the app listens on
MODEL_PATH	/app/models/best.pt	Path to the model file inside container
DEFAULT_CONFIDENCE_THRESHOLD	0.3	Minimum confidence to report a detection
USE_HTTPS	false	Set to true to enable SSL (requires certs)

Export to Sheets

⚠️ Troubleshooting
1. "ImportError: libGL.so.1"

Cause: Missing system dependencies in the Docker image.

Fix: Ensure your Dockerfile installs libgl1 and libglib2.0-0 (Already included in the provided Dockerfile).

2. "Image not found"

Cause: You are providing a local Windows path (e.g., C:\Users\...) instead of the container path.

Fix: Always use relative paths mapped in the volume, e.g., images/filename.jpg.

3. "Connection Refused"

Cause: Docker container is not running or port 5001 is blocked.

Fix: Run docker ps to see if the container is active.


***

### How to use this
1.  Create a file named `README.md` in your folder.
2.  Paste the content above into it.
3.  If you push this code to GitHub/GitLab, this file will automatically be rendered as the front page of your repository.