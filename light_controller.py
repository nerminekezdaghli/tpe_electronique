from enum import Enum
import time

class LightState(Enum):
    RED = "RED"
    YELLOW = "YELLOW"
    GREEN = "GREEN"

class LightController:
    def __init__(self, hardware_comm=None):
        self.state = LightState.RED
        self.hardware = hardware_comm
        self.last_transition_time = time.time()
        self.duration = 0

    def set_state(self, new_state, duration):
        self.state = new_state
        self.duration = duration
        self.last_transition_time = time.time()
        
        print(f"Traffic Light changed to {new_state.value} for {duration} seconds.")
        
        if self.hardware:
            self.hardware.send_state(new_state.value)

    def is_expired(self):
        return (time.time() - self.last_transition_time) >= self.duration

    def update(self, next_action_callback):
        if self.is_expired():
            next_action_callback()
