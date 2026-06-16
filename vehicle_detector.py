try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
import cv2
import os

class VehicleDetector:
    def __init__(self, model_path="yolov8n.pt", conf_threshold=0.5):
        self.yolo_available = YOLO_AVAILABLE
        if self.yolo_available:
            try:
                self.model = YOLO(model_path)
            except Exception:
                self.yolo_available = False
        
        if not self.yolo_available:
            print("⚠️ YOLO not available (32-bit Python?). Using HAAR Cascade fallback.")
            cascade_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "models", "cars.xml")
            self.cascade = cv2.CascadeClassifier(cascade_path)
            
        self.conf_threshold = conf_threshold
        self.vehicle_classes = [2, 3, 5, 7]

    def detect(self, frame):
        if self.yolo_available:
            # Perform YOLO detection
            results = self.model(frame, conf=self.conf_threshold, verbose=False)
            detections = []
            for r in results:
                for box in r.boxes:
                    cls_id = int(box.cls[0])
                    if cls_id in self.vehicle_classes:
                        coords = box.xyxy[0].tolist() 
                        conf = float(box.conf[0])
                        detections.append({
                            "class": self.model.names[cls_id],
                            "bbox": coords,
                            "confidence": conf
                        })
            return detections
        else:
            # Fallback for 32-bit: HAAR Cascade
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            cars = self.cascade.detectMultiScale(gray, 1.1, 1)
            detections = []
            for (x, y, w, h) in cars:
                detections.append({
                    "class": "vehicle",
                    "bbox": [x, y, x+w, y+h],
                    "confidence": 1.0
                })
            return detections

    def draw_detections(self, frame, detections):
        for det in detections:
            x1, y1, x2, y2 = map(int, det["bbox"])
            label = f"{det['class']} {det['confidence']:.2f}"
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        return frame
