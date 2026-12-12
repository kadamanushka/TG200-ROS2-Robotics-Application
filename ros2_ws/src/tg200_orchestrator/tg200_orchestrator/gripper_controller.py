
class GripperController:
    """Prepare gripper commands for the TG200 gripper node."""

    def __init__(self, node):
        self.node = node

    def close_gripper(self):
        self.node.get_logger().info("TG200 close command requested")

    def open_gripper(self):
        self.node.get_logger().info("TG200 open command requested")
