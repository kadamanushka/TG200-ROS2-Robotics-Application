
class MoveItController:
    """
    MoveIt execution adapter.

    The MoveIt planning component and robot configuration must be
    connected before motion can be executed.
    """

    def __init__(self, node):
        self.node = node
        self.group_name = "ur_manipulator"
        self.planning_frame = "base_link"

    def move_to_pose(self, target_pose):
        self.node.get_logger().info(
            "MoveIt target received: "
            f"x={target_pose.position.x:.3f}, "
            f"y={target_pose.position.y:.3f}, "
            f"z={target_pose.position.z:.3f}"
        )

        # Actual MoveIt planning and execution will be connected here.
        return False
