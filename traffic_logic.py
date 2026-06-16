import time

class TrafficLogic:
    def __init__(self, min_green=10, max_green=60, yellow=3):
        self.min_green = min_green
        self.max_green = max_green
        self.yellow = yellow
        
    def calculate_green_time(self, density_count, low_thresh=2, high_thresh=10):
        """
        Dynamic calculation of green light time.
        Example: linear scaling between min and max based on vehicle count.
        """
        if density_count <= low_thresh:
            return self.min_green
        
        if density_count >= high_thresh:
            return self.max_green
            
        # Linear interpolation
        ratio = (density_count - low_thresh) / (high_thresh - low_thresh)
        calculated_time = self.min_green + ratio * (self.max_green - self.min_green)
        return int(calculated_time)
