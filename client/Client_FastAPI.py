import os
import requests
import json

# Configuration
API_URL = "http://localhost:5001/api/classify"
IMAGES_DIR = "images"  # Local folder containing images
CONFIDENCE = 0.3

def test_api():
    # 1. Check if local folder exists
    if not os.path.exists(IMAGES_DIR):
        print(f"❌ Error: Directory '{IMAGES_DIR}' not found.")
        print("   Please create it and add some test images.")
        return

    # 2. Get all image files
    valid_extensions = ('.jpg', '.jpeg', '.png', '.bmp')
    image_files = [f for f in os.listdir(IMAGES_DIR) if f.lower().endswith(valid_extensions)]

    if not image_files:
        print(f"⚠️  No images found in '{IMAGES_DIR}'. Add some .jpg or .png files!")
        return

    print(f"🚀 Found {len(image_files)} images. Starting inference...\n")
    print(f"{'IMAGE NAME':<25} | {'PREDICTION':<15} | {'CONFIDENCE':<10} | {'TIME (ms)':<10}")
    print("-" * 70)

    # 3. Loop through images and send requests
    for img_name in image_files:
        # NOTE: We send "images/filename.jpg" because that is how 
        # the container sees the file (mapped via docker-compose volume)
        container_path = f"images/{img_name}"
        
        payload = {
            "image_path": container_path,
            "confidence_threshold": CONFIDENCE
        }

        try:
            response = requests.post(API_URL, json=payload)
            
            if response.status_code == 200:
                data = response.json()
                pred_class = data.get('predicted_class') or "No Detection"
                conf = data.get('confidence', 0.0)
                time_ms = data.get('inference_time_ms', 0)
                
                print(f"{img_name:<25} | {pred_class:<15} | {conf:.1%}     | {time_ms:<10}")
            else:
                print(f"{img_name:<25} | ❌ Error {response.status_code}: {response.text}")

        except requests.exceptions.ConnectionError:
            print("❌ Error: Could not connect to API. Is Docker running?")
            break
        except Exception as e:
            print(f"❌ Error processing {img_name}: {e}")

if __name__ == "__main__":
    # Ensure requests library is installed: pip install requests
    test_api()