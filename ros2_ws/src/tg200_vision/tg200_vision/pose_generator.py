
"""
Deterministic simulated vision detections for TG200.
"""

from copy import deepcopy


class PoseGenerator:

    def __init__(self):
        self.scenarios = {
            "good": [
                {
                    "object_id": "object_001",
                    "x": 0.30,
                    "y": 0.20,
                    "z": 0.50,
                    "confidence": 0.95,
                    "valid": True,
                }
            ],
            "low_confidence": [
                {
                    "object_id": "object_002",
                    "x": 0.30,
                    "y": 0.20,
                    "z": 0.50,
                    "confidence": 0.25,
                    "valid": True,
                }
            ],
            "invalid": [
                {
                    "object_id": "object_003",
                    "x": 0.30,
                    "y": 0.20,
                    "z": 0.50,
                    "confidence": 0.90,
                    "valid": False,
                }
            ],
            "missing": [],
            "multiple": [
                {
                    "object_id": "object_004",
                    "x": 0.20,
                    "y": 0.10,
                    "z": 0.40,
                    "confidence": 0.80,
                    "valid": True,
                },
                {
                    "object_id": "object_005",
                    "x": 0.30,
                    "y": 0.20,
                    "z": 0.50,
                    "confidence": 0.95,
                    "valid": True,
                },
                {
                    "object_id": "object_006",
                    "x": 0.40,
                    "y": 0.30,
                    "z": 0.60,
                    "confidence": 0.40,
                    "valid": True,
                },
            ],
        }

    def generate(self, scenario="good"):
        if scenario not in self.scenarios:
            raise ValueError(
                f"Unknown vision scenario: {scenario}"
            )

        return deepcopy(self.scenarios[scenario])

    def get_scenarios(self):
        return list(self.scenarios.keys())


_generator = PoseGenerator()


def generate_detections(scenario="good"):
    """Generate detections for the selected scenario."""
    return _generator.generate(scenario)
