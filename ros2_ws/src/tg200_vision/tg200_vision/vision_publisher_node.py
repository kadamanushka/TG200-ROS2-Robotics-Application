
"""
ROS 2 simulated vision publisher for TG200 robotics application.
"""

import rclpy
from rclpy.node import Node

from tg200_interfaces.msg import Detection, DetectionArray

from .pose_generator import generate_detections


class VisionPublisherNode(Node):

    def __init__(self):
        super().__init__("vision_publisher_node")

        # Declare ROS parameters.
        self.declare_parameter("scenario", "good")
        self.declare_parameter("publish_rate", 1.0)
        self.declare_parameter("frame_id", "camera_frame")

        # Read parameters.
        self.scenario = self.get_parameter(
            "scenario"
        ).value

        self.frame_id = self.get_parameter(
            "frame_id"
        ).value

        publish_rate = self.get_parameter(
            "publish_rate"
        ).value

        # Validate configuration at startup.
        if publish_rate <= 0:
            raise ValueError(
                "publish_rate must be greater than zero"
            )

        if not self.frame_id:
            raise ValueError(
                "frame_id cannot be empty"
            )

        # Validate scenario before starting publisher.
        generate_detections(self.scenario)

        # Create publisher.
        self.publisher = self.create_publisher(
            DetectionArray,
            "/vision/detections",
            10
        )

        # Create publishing timer.
        self.timer = self.create_timer(
            1.0 / publish_rate,
            self.publish_detections
        )

        self.get_logger().info(
            f"Vision publisher initialized. "
            f"Scenario: {self.scenario}, "
            f"Frame: {self.frame_id}, "
            f"Rate: {publish_rate} Hz"
        )

    def publish_detections(self):

        detection_data = generate_detections(
            self.scenario
        )

        message = DetectionArray()

        # Header timestamp and coordinate frame.
        message.header.stamp = (
            self.get_clock().now().to_msg()
        )

        message.header.frame_id = self.frame_id

        # Populate detection messages.
        for item in detection_data:

            detection = Detection()

            detection.object_id = item["object_id"]

            detection.pose.position.x = item["x"]
            detection.pose.position.y = item["y"]
            detection.pose.position.z = item["z"]

            # Identity orientation.
            detection.pose.orientation.x = 0.0
            detection.pose.orientation.y = 0.0
            detection.pose.orientation.z = 0.0
            detection.pose.orientation.w = 1.0

            detection.confidence = float(
                item["confidence"]
            )

            detection.valid = bool(
                item["valid"]
            )

            message.detections.append(detection)

        # Publish DetectionArray.
        self.publisher.publish(message)

        self.get_logger().info(
            f"Published {len(message.detections)} "
            f"detections using scenario: {self.scenario}"
        )


def main(args=None):

    rclpy.init(args=args)

    node = None

    try:
        node = VisionPublisherNode()
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    except Exception as error:
        print(f"Vision publisher error: {error}")
        raise

    finally:
        if node is not None:
            node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()

