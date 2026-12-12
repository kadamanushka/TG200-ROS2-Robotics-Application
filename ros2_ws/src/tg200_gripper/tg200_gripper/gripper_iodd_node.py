import json
import threading

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

from .iodd_parser import IODDParser
from .gripper_simulator import GripperSimulator
from .mqtt_client import MQTTClient
from .process_data import (
    encode_process_data,
    decode_process_data,
    encode_output,
)


IODD_FILE = "/workspace/iodd/TwoGrip-TG200-IODD1.1.xml"


class GripperIODDNode(Node):

    def __init__(self):
        super().__init__("tg200_gripper_node")

        self.lock = threading.RLock()

        # Load the TG200 IODD configuration.
        self.iodd_config = IODDParser(IODD_FILE).parse()

        self.get_logger().info(
            "Loaded IODD: " +
            self.iodd_config["device"]["device_name"]
        )

        # Initialize the gripper simulator.
        self.gripper = GripperSimulator(
            self.iodd_config,
            settling_time=0.8
        )

        # ROS 2 interfaces.
        self.status_publisher = self.create_publisher(
            String,
            "/tg200/gripper/status",
            10
        )

        self.event_publisher = self.create_publisher(
            String,
            "/tg200/gripper/events",
            10
        )

        self.command_subscriber = self.create_subscription(
            String,
            "/tg200/gripper/command",
            self.ros_command_callback,
            10
        )

        # MQTT interface.
        self.mqtt = MQTTClient(
            on_message=self.handle_mqtt_message
        )

        self.mqtt.connect()

        self.get_logger().info("TG200 MQTT client started")

        # Update and publish gripper status.
        self.timer = self.create_timer(
            0.1,
            self.update_gripper
        )

        self.last_status = None

        self.get_logger().info(
            "TG200 Gripper IODD Node initialized successfully"
        )

    def publish_event(self, event):
        message = String()
        message.data = json.dumps(event)

        self.event_publisher.publish(message)

        self.mqtt.publish_event(event)

    def publish_status(self):
        with self.lock:
            snapshot = self.gripper.get_status()

            input_values = {
                "Part Gripped": snapshot["part_gripped"],
                "Gripper Fully Open": snapshot["gripper_open"],
                "Gripper Fully Closed": snapshot["gripper_closed"]
            }

            raw_input = encode_process_data(
                input_values,
                self.iodd_config["process_data_input"]
            )

            decoded_input = decode_process_data(
                raw_input,
                self.iodd_config["process_data_input"]
            )

            status = {
                "device": self.iodd_config["device"]["product_id"],
                "raw_process_data": raw_input,
                "process_data": decoded_input,
                "moving": snapshot["moving"],
                "gripping_force": snapshot["gripping_force"],
                "cycle_counter": snapshot["cycle_counter"]
            }

        message = String()
        message.data = json.dumps(status)

        self.status_publisher.publish(message)
        self.mqtt.publish_status(status)

    def update_gripper(self):
        with self.lock:
            self.gripper.update()
            snapshot = self.gripper.get_status_snapshot()

        if snapshot != self.last_status:
            self.publish_status()
            self.last_status = snapshot.copy()

    def process_command(self, payload, source):
        request_id = payload.get("request_id")

        if not isinstance(request_id, str) or not request_id:
            raise ValueError("A non-empty request_id is required")

        commands = payload.get("commands")

        if not isinstance(commands, dict):
            raise ValueError(
                "Payload must contain a commands dictionary"
            )

        raw_output = encode_output(
            commands,
            self.iodd_config
        )

        close_command = commands.get(
            "Command: Close Gripper", False
        )

        open_command = commands.get(
            "Command: Open Gripper", False
        )

        if close_command == open_command:
            raise ValueError(
                "Exactly one gripper command must be True"
            )

        object_present = payload.get("object_present")

        if object_present is not None and type(object_present) is not bool:
            raise ValueError("object_present must be a boolean")

        with self.lock:

            if object_present is not None:
                self.gripper.simulate_object(object_present)

            if close_command:
                self.gripper.close()
                action = "CLOSE"
            else:
                self.gripper.open()
                action = "OPEN"

        response = {
            "event": "COMMAND_ACCEPTED",
            "request_id": request_id,
            "source": source,
            "action": action,
            "raw_process_data": raw_output,
            "state": "MOVING"
        }

        self.publish_event(response)

        self.get_logger().info(
            f"{action} command accepted: {request_id}"
        )

    def handle_parameter_read(self, payload):
        request_id = payload.get("request_id")
        index = payload.get("index")

        if not isinstance(request_id, str) or not request_id:
            raise ValueError("A non-empty request_id is required")

        if isinstance(index, bool) or not isinstance(index, int):
            raise ValueError("Parameter index must be an integer")

        with self.lock:
            value = self.gripper.read_parameter(index)

        name = next(
            name
            for name, details in self.iodd_config["parameters"].items()
            if details["index"] == index
        )

        response = {
            "request_id": request_id,
            "index": index,
            "parameter": name,
            "value": value,
            "status": "SUCCESS"
        }

        self.mqtt.publish_parameter_response(response)

    def handle_parameter_write(self, payload):
        request_id = payload.get("request_id")
        index = payload.get("index")
        value = payload.get("value")

        if not isinstance(request_id, str) or not request_id:
            raise ValueError("A non-empty request_id is required")

        if isinstance(index, bool) or not isinstance(index, int):
            raise ValueError("Parameter index must be an integer")

        with self.lock:
            self.gripper.write_parameter(index, value)

        name = next(
            name
            for name, details in self.iodd_config["parameters"].items()
            if details["index"] == index
        )

        response = {
            "request_id": request_id,
            "index": index,
            "parameter": name,
            "value": value,
            "status": "SUCCESS"
        }

        self.mqtt.publish_parameter_response(response)

    def handle_mqtt_message(self, topic, payload):
        try:
            if topic == self.mqtt.topics["process_out"]:
                self.process_command(payload, "MQTT")

            elif topic == self.mqtt.topics["parameter_read"]:
                self.handle_parameter_read(payload)

            elif topic == self.mqtt.topics["parameter_write"]:
                self.handle_parameter_write(payload)

        except Exception as error:
            self.get_logger().error(
                f"MQTT request failed: {error}"
            )

            self.publish_event({
                "event": "REQUEST_FAILED",
                "topic": topic,
                "request_id": payload.get("request_id"),
                "error": str(error)
            })

    def ros_command_callback(self, message):
        try:
            payload = json.loads(message.data)

            if not isinstance(payload, dict):
                raise ValueError("ROS command must be a JSON object")

            self.process_command(payload, "ROS2")

        except Exception as error:
            self.get_logger().error(
                f"ROS command failed: {error}"
            )

            self.publish_event({
                "event": "ROS_COMMAND_FAILED",
                "error": str(error)
            })

    def destroy_node(self):
        if hasattr(self, "mqtt"):
            self.mqtt.disconnect()

        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)

    node = None

    try:
        node = GripperIODDNode()
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    except Exception as error:
        print(f"TG200 node startup/runtime error: {error}")
        raise

    finally:
        if node is not None:
            node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
