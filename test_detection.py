import sys
import os
import cv2

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.detection.vehicle_detector import VehicleDetector

def test_camera():
    print("Testing Camera...")
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open camera.")
        return
    
    ret, frame = cap.read()
    if ret:
        print("Camera working! Frame captured.")
        cv2.imshow("Test", frame)
        cv2.waitKey(2000)
    else:
        print("Error: Could not read frame.")
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    test_camera()
