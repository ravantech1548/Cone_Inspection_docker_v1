import os
import requests

# Your Oracle Cloud IP
API_URL = "http://140.245.38.152:5001/api/classify"
IMAGES_DIR = "images"  # Your local folder on Windows
CONFIDENCE = 0.3

def test_api():
    if not os.path.exists(IMAGES_DIR):
        print(f"❌ Error: Directory '{IMAGES_DIR}' not found.")
        return

    # Get list of images
    image_files = [f for f in os.listdir(IMAGES_DIR) if f.lower().endswith(('.jpg', '.png'))]
    print(f"🚀 Found {len(image_files)} images. Uploading to remote server...\n")

    for img_name in image_files:
        local_path = os.path.join(IMAGES_DIR, img_name)
        
        # CRITICAL CHANGE: Open file in Binary Read mode ('rb')
        with open(local_path, "rb") as f:
            # Prepare the payload
            # 'file': matches the argument name in FastAPI
            files_payload = {"file": (img_name, f, "image/jpeg")}
            data_payload = {"confidence_threshold": str(CONFIDENCE)}

            try:
                response = requests.post(API_URL, files=files_payload, data=data_payload)
                
                if response.status_code == 200:
                    res = response.json()
                    pred = res.get('predicted_class', 'Unknown')
                    conf = res.get('confidence', 0.0)
                    print(f"✅ {img_name:<20} | {pred:<15} | {conf:.1%}")
                else:
                    print(f"❌ {img_name:<20} | Error {response.status_code}: {response.text}")
            
            except Exception as e:
                print(f"❌ Connection Error: {e}")

if __name__ == "__main__":
    test_api()