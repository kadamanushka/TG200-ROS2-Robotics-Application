import math
from geometry_msgs.msg import PoseStamped
from rclpy.duration import Duration
from tf2_ros import TransformException

class PoseValidator:
    """Validates vision detections before they reach the motion controller."""

    def __init__(self, min_confidence=0.70):
        self.min_confidence = min_confidence

    def _validate_pose(self, detection):
        """Check that position and orientation contain valid numbers."""

        try:
            position = detection.pose.position
            orientation = detection.pose.orientation

            values = [
                position.x,
                position.y,
                position.z,
                orientation.x,
                orientation.y,
                orientation.z,
                orientation.w,
            ]

            if not all(math.isfinite(float(value)) for value in values):
                return False, "Pose contains non-finite values"

            quaternion_norm = math.sqrt(
                orientation.x ** 2
                + orientation.y ** 2
                + orientation.z ** 2
                + orientation.w ** 2
            )

            if quaternion_norm < 1e-6:
                return False, "Invalid orientation quaternion"

            return True, "Pose is valid"

        except (AttributeError, TypeError, ValueError):
            return False, "Detection has an invalid pose structure"

    def validate_detections(self, detections):
        """
        Select the highest-confidence valid detection.

        Returns:
            (selected_detection, message)

        If no detection is acceptable, selected_detection is None.
        """

        if not detections:
            return None, "No objects detected"

        valid_detections = []
        rejected_count = 0

        for detection in detections:

            if not detection.valid:
                rejected_count += 1
                continue

            try:
                confidence = float(detection.confidence)
            except (TypeError, ValueError):
                rejected_count += 1
                continue

            if not math.isfinite(confidence):
                rejected_count += 1
                continue

            if confidence < self.min_confidence or confidence > 1.0:
                rejected_count += 1
                continue

            if not detection.object_id:
                rejected_count += 1
                continue

            pose_valid, _ = self._validate_pose(detection)

            if not pose_valid:
                rejected_count += 1
                continue

            valid_detections.append(detection)

        if not valid_detections:
            return None, (
                f"No valid detections found. Rejected: {rejected_count}"
            )

        # Select the detection with the highest confidence.
        # Python max keeps the first item when confidence values are tied.
        selected = max(
            valid_detections,
            key=lambda item: float(item.confidence)
        )

        return selected, (
            f"Accepted object: {selected.object_id}, "
            f"confidence: {selected.confidence:.2f}, "
            f"rejected: {rejected_count}"
        )
