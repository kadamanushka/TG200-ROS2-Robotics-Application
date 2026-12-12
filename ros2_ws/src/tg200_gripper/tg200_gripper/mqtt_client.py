import json
import logging
import threading

import paho.mqtt.client as mqtt


class MQTTClient:

    def __init__(
        self,
        host="localhost",
        port=1883,
        on_message=None,
        client_id="tg200_gripper_ros2"
    ):
        self.host = host
        self.port = port
        self.on_message_handler = on_message
        self.connected = threading.Event()

        self.topics = {
            "process_out": "tg200/gripper/process_data/out",
            "process_in": "tg200/gripper/process_data/in",
            "parameter_read": "tg200/gripper/parameters/read",
            "parameter_write": "tg200/gripper/parameters/write",
            "parameter_response": "tg200/gripper/parameters/response",
            "events": "tg200/gripper/events"
        }

        self.client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            client_id=client_id
        )

        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message

    def connect(self):
        logging.info(
            "Connecting to MQTT broker at %s:%s",
            self.host,
            self.port
        )

        self.client.connect(self.host, self.port, keepalive=60)
        self.client.loop_start()

    def _on_connect(self, client, userdata, flags, reason_code, properties):
        if reason_code.is_failure:
            logging.error("MQTT connection failed: %s", reason_code)
            return

        self.connected.set()
        logging.info("Connected to MQTT broker")

        client.subscribe([
            (self.topics["process_out"], 1),
            (self.topics["parameter_read"], 1),
            (self.topics["parameter_write"], 1)
        ])

    def _on_disconnect(
        self, client, userdata, disconnect_flags, reason_code, properties
    ):
        self.connected.clear()
        logging.warning("MQTT disconnected: %s", reason_code)

    def _on_message(self, client, userdata, message):
        try:
            payload = json.loads(message.payload.decode("utf-8"))

            if not isinstance(payload, dict):
                raise ValueError("MQTT payload must be a JSON object")

            if self.on_message_handler:
                self.on_message_handler(message.topic, payload)

        except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
            logging.error("Invalid MQTT message: %s", error)
            self.publish(
                self.topics["events"],
                {
                    "event": "INVALID_MESSAGE",
                    "topic": message.topic,
                    "error": str(error)
                }
            )
        except Exception:
            logging.exception("MQTT message handler failed")

    def publish(self, topic, payload):
        if not self.connected.is_set():
            logging.warning("MQTT not connected; cannot publish to %s", topic)
            return False

        try:
            result = self.client.publish(
                topic,
                json.dumps(payload),
                qos=1
            )

            if result.rc != mqtt.MQTT_ERR_SUCCESS:
                logging.error("MQTT publish failed: %s", result.rc)
                return False

            return True

        except (TypeError, ValueError):
            logging.exception("Could not serialize MQTT payload")
            return False

    def publish_status(self, status):
        return self.publish(self.topics["process_in"], status)

    def publish_parameter_response(self, response):
        return self.publish(self.topics["parameter_response"], response)

    def publish_event(self, event):
        return self.publish(self.topics["events"], event)

    def disconnect(self):
        self.client.disconnect()
        self.client.loop_stop()
        self.connected.clear()
        logging.info("MQTT client stopped")
