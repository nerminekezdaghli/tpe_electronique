import sys
import os
import cv2

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
    sys.path.insert(0, os.path.join(project_root, 'src'))

from detection.vehicle_detector import VehicleDetector

def test_all_images():
    images_dir = os.path.join("data", "images")
    output_dir = os.path.join("data", "images", "results")
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    print("Initializing detector...")
    detector = VehicleDetector()
    
    image_files = [f for f in os.listdir(images_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    
    if not image_files:
        print(f"No images found in {images_dir}")
        return

    print(f"Found {len(image_files)} images. Starting batch detection...")

    for img_name in image_files:
        img_path = os.path.join(images_dir, img_name)
        print(f"\nProcessing: {img_name}")
        
        frame = cv2.imread(img_path)
        if frame is None:
            print(f" ! Could not read {img_name}")
            continue
            
        detections = detector.detect(frame)
        print(f" > Found {len(detections)} vehicles.")
        
        result_frame = detector.draw_detections(frame, detections)
        out_path = os.path.join(output_dir, f"detected_{img_name}")
        cv2.imwrite(out_path, result_frame)
        print(f" > Saved to {out_path}")

if __name__ == "__main__":
    test_all_images()
