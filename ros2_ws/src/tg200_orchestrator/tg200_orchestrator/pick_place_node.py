
import rclpy

from rclpy.node import Node
from rclpy.action import ActionServer, GoalResponse

from tg200_interfaces.action import PickPlace

from .grasp_validator import GraspValidator
from .motion_controller import MotionController
from .recovery_manager import RecoveryManager


class PickPlaceNode(Node):

    def __init__(self):
        super().__init__("pick_place_node")

        self.motion = MotionController()
        self.grasp = GraspValidator()
        self.recovery = RecoveryManager(max_attempts=3)

        self.action_server = ActionServer(
            self,
            PickPlace,
            "pick_place",
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback,
        )

        self.get_logger().info(
            "TG200 Pick and Place Action Server Ready"
        )

    def goal_callback(self, goal_request):
        if not goal_request.object_id:
            self.get_logger().warning("Rejected empty object ID")
            return GoalResponse.REJECT

        if not self.motion.validate_pose(
            goal_request.target_pose.pose
        ):
            self.get_logger().warning("Rejected invalid target pose")
            return GoalResponse.REJECT

        return GoalResponse.ACCEPT

    async def execute_callback(self, goal_handle):
        result = PickPlace.Result()
        feedback = PickPlace.Feedback()

        self.recovery.start()

        feedback.current_state = "VALIDATING_TARGET"
        feedback.attempt = 0
        goal_handle.publish_feedback(feedback)

        if goal_handle.is_cancel_requested:
            goal_handle.canceled()
            result.success = False
            result.message = "Operation cancelled"
            result.attempts = 0
            return result

        result.success = False
        result.message = (
            "Target validated. Robot and gripper execution "
            "are not yet integrated."
        )
        result.attempts = 0

        self.recovery.reset()
        goal_handle.abort()

        return result


def main(args=None):
    rclpy.init(args=args)

    node = PickPlaceNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()

