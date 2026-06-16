
import sys
import os
import cv2
import time

# Add the project root to sys.path to ensure modules can be found
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
    # Also add src to path for direct imports
    sys.path.insert(0, os.path.join(project_root, 'src'))

from src.detection.vehicle_detector import VehicleDetector
from src.detection.traffic_density import TrafficDensityCalculator
from src.control.traffic_logic import TrafficLogic
from src.control.light_controller import LightController, LightState
from src.hardware.esp32_comm import ESP32Comm
from src.utils.config import load_config

def main():
    # Load Configuration
    config = load_config()
    
    # Initialize components
    detector = VehicleDetector(
        model_path=config['detection']['model_path'],
        conf_threshold=config['detection']['confidence_threshold']
    )
    
    logic = TrafficLogic(
        min_green=config['traffic_logic']['min_green_time'],
        max_green=config['traffic_logic']['max_green_time'],
        yellow=config['traffic_logic']['yellow_time']
    )
    
    hardware = ESP32Comm(
        port=config['hardware']['port'],
        baudrate=config['hardware']['baudrate'],
        enabled=config['hardware']['enabled']
    )
    
    controller = LightController(hardware)
    
    # Start with RED
    controller.set_state(LightState.RED, 5) # Initial wait
    
    # Camera setup
    cap = cv2.VideoCapture(config['camera']['device_id'])
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config['camera']['width'])
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config['camera']['height'])

    print("System Running... Press 'q' to exit.")

    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            # 1. Detect Vehicles
            detections = detector.detect(frame)
            density_count = TrafficDensityCalculator.calculate_density(detections)
            density_level = TrafficDensityCalculator.get_density_level(
                density_count,
                low_thresh=config['traffic_logic']['density_threshold_low'],
                high_thresh=config['traffic_logic']['density_threshold_high']
            )

            # 2. Logic & Light Control
            if controller.is_expired():
                if controller.state == LightState.RED:
                    # Time to go green! Calculate how long based on density
                    green_time = logic.calculate_green_time(
                        density_count,
                        low_thresh=config['traffic_logic']['density_threshold_low'],
                        high_thresh=config['traffic_logic']['density_threshold_high']
                    )
                    controller.set_state(LightState.GREEN, green_time)
                
                elif controller.state == LightState.GREEN:
                    # Transition to yellow
                    controller.set_state(LightState.YELLOW, logic.yellow)
                
                elif controller.state == LightState.YELLOW:
                    # Back to red for a fixed cycle or next lane (simulated)
                    controller.set_state(LightState.RED, 5)

            # 3. Visualization
            frame = detector.draw_detections(frame, detections)
            
            # Info overlay
            status_text = f"State: {controller.state.value} | Density: {density_level} ({density_count})"
            cv2.putText(frame, status_text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Simple timer overlay
            remaining = int(controller.duration - (time.time() - controller.last_transition_time))
            cv2.putText(frame, f"Timer: {remaining}s", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            cv2.imshow('Smart Traffic Light - Real Time', frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()
        hardware.close()

if __name__ == "__main__":
    main()
