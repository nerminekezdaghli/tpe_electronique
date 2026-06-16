# test_esp32.py
# Quick test to verify that ESP32 receives commands and controls LEDs

from src.hardware.esp32_comm import ESP32Comm
from src.utils.config import load_config

if __name__ == "__main__":
    cfg = load_config()
    esp = ESP32Comm(port=cfg['hardware']['port'],
                    baudrate=cfg['hardware']['baudrate'],
                    enabled=cfg['hardware']['enabled'])
    if not esp.enabled:
        print("ESP32 communication disabled in config. Set hardware.enabled: true")
    else:
        # Send each color with a short pause
        import time
        for state in ["RED", "GREEN", "YELLOW", "OFF"]:
            print(f"Sending {state}")
            esp.send_state(state, duration=0)
            time.sleep(2)
        esp.close()
