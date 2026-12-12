
class GraspValidator:
    """Validate the simulated gripper grasp state."""

    def __init__(self):
        self.required_fields = [
            "part_gripped",
            "gripper_open",
            "gripper_closed",
            "moving",
        ]

    def validate(self, status):
        """Return whether an object was successfully grasped."""

        if not isinstance(status, dict):
            return False, "Invalid gripper status"

        for field in self.required_fields:
            if field not in status:
                return False, f"Missing status field: {field}"

        if status["moving"]:
            return False, "Gripper is still moving"

        if status["gripper_open"]:
            return False, "Gripper is open"

        if not status["gripper_closed"]:
            return False, "Gripper is not closed"

        if not status["part_gripped"]:
            return False, "No object detected in gripper"

        return True, "Object successfully grasped"
def validate_grasp(status):
    if status["part_gripped"] and status["gripper_closed"]:
        return True
    return False
