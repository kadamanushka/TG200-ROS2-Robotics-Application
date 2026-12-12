import time


class GripperSimulator:

    def __init__(self, iodd_config, settling_time=0.8):
        if settling_time <= 0:
            raise ValueError("settling_time must be greater than zero")

        self.iodd_config = iodd_config
        self.settling_time = settling_time

        self.gripping_force = 50
        self.cycle_counter = 0

        self.part_gripped = False
        self.gripper_open = True
        self.gripper_closed = False
        self.moving = False

        self.object_present = False
        self.target_state = None
        self.movement_deadline = None

    def open(self):
        self.update()

        if self.moving:
            raise RuntimeError("Gripper is already moving")

        self.moving = True
        self.target_state = "open"
        self.movement_deadline = time.monotonic() + self.settling_time
        print("Gripper opening...")

    def close(self):
        self.update()

        if self.moving:
            raise RuntimeError("Gripper is already moving")

        self.moving = True
        self.target_state = "closed"
        self.movement_deadline = time.monotonic() + self.settling_time
        print("Gripper closing...")

    def update(self):
        if not self.moving:
            return self.get_status_snapshot()

        if time.monotonic() < self.movement_deadline:
            return self.get_status_snapshot()

        if self.target_state == "closed":
            self.gripper_open = False
            self.gripper_closed = True
            self.part_gripped = self.object_present
            self.cycle_counter += 1

        elif self.target_state == "open":
            self.gripper_open = True
            self.gripper_closed = False
            self.part_gripped = False

        self.moving = False
        self.target_state = None
        self.movement_deadline = None

        print("Gripper movement completed.")
        return self.get_status_snapshot()

    def get_status_snapshot(self):
        return {
            "part_gripped": self.part_gripped,
            "gripper_open": self.gripper_open,
            "gripper_closed": self.gripper_closed,
            "moving": self.moving,
            "gripping_force": self.gripping_force,
            "cycle_counter": self.cycle_counter
        }

    def get_status(self):
        self.update()
        return self.get_status_snapshot()

    def read_parameter(self, parameter):
        parameters = self.iodd_config["parameters"]

        if isinstance(parameter, int):
            matches = [
                name for name, details in parameters.items()
                if details["index"] == parameter
            ]
            if not matches:
                raise KeyError(f"Unknown parameter index: {parameter}")
            parameter = matches[0]

        if parameter not in parameters:
            raise KeyError(f"Unknown parameter: {parameter}")

        if parameter == "V_GrippingForce":
            return self.gripping_force

        if parameter == "V_CycleCounter":
            return self.cycle_counter

        raise NotImplementedError(
            f"Simulation not implemented for parameter: {parameter}"
        )

    def write_parameter(self, parameter, value):
        parameters = self.iodd_config["parameters"]

        if isinstance(parameter, int):
            matches = [
                name for name, details in parameters.items()
                if details["index"] == parameter
            ]
            if not matches:
                raise KeyError(f"Unknown parameter index: {parameter}")
            parameter = matches[0]

        if parameter not in parameters:
            raise KeyError(f"Unknown parameter: {parameter}")

        details = parameters[parameter]

        if details["access"] not in ("wo", "rw"):
            raise PermissionError(
                f"Parameter {parameter} is read-only"
            )

        if parameter == "V_GrippingForce":
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError("Gripping force must be an integer")

            if not 0 <= value <= 100:
                raise ValueError("Gripping force must be between 0 and 100")

            self.gripping_force = value
            return

        raise NotImplementedError(
            f"Writing is not implemented for parameter: {parameter}"
        )

    def simulate_object(self, present=True):
        if type(present) is not bool:
            raise TypeError("present must be a boolean")

        self.object_present = present
        print(f"Simulated object presence: {present}")
