class TrafficDensityCalculator:
    @staticmethod
    def calculate_density(detections):
        """
        Calculates density based on the number of vehicles detected.
        In a real scenario, this could involve zone tracking or speed analysis.
        """
        return len(detections)

    @staticmethod
    def get_density_level(count, low_thresh=2, high_thresh=10):
        if count <= low_thresh:
            return "LOW"
        elif count <= high_thresh:
            return "MEDIUM"
        else:
            return "HIGH"
