import math
import copy


class MotionController:
    """Prepare pick-and-place poses and manage motion states."""

    def __init__(self, approach_height=0.10, lift_height=0.15):
        self.approach_height = approach_height
        self.lift_height = lift_height
        self.current_state = "IDLE"

    def validate_pose(self, pose):
        values = [
            pose.position.x,
            pose.position.y,
            pose.position.z,
            pose.orientation.x,
            pose.orientation.y,
            pose.orientation.z,
            pose.orientation.w,
        ]

        if not all(math.isfinite(v) for v in values):
            return False

        if not -2.0 <= pose.position.x <= 2.0:
            return False

        if not -2.0 <= pose.position.y <= 2.0:
            return False

        if not 0.0 <= pose.position.z <= 2.0:
            return False

        q = pose.orientation
        norm = math.sqrt(
            q.x**2 + q.y**2 + q.z**2 + q.w**2
        )

        return abs(norm - 1.0) < 0.01

    def create_approach_pose(self, pose):
        if not self.validate_pose(pose):
            raise ValueError("Invalid target pose")

        approach = copy.deepcopy(pose)
        approach.position.z += self.approach_height
        return approach

    def create_lift_pose(self, pose):
        if not self.validate_pose(pose):
            raise ValueError("Invalid target pose")

        lift = copy.deepcopy(pose)
        lift.position.z += self.lift_height
        return lift

    def create_retreat_pose(self, pose):
        return self.create_approach_pose(pose)

    def set_state(self, state):
        self.current_state = state
        print(f"[MOTION] State: {state}")
