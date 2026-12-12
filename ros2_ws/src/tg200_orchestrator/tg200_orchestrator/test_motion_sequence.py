from geometry_msgs.msg import Pose

from motion_controller import MotionController
from pick_place_sequence import PickPlaceSequence


def main():
    pose = Pose()
    pose.position.x = 0.30
    pose.position.y = 0.20
    pose.position.z = 0.50

    pose.orientation.w = 1.0

    motion = MotionController()
    sequence = PickPlaceSequence(motion)

    for state, target in sequence.get_sequence(pose):
        motion.set_state(state)

        if target is not None:
            print(
                f"Target: x={target.position.x:.2f}, "
                f"y={target.position.y:.2f}, "
                f"z={target.position.z:.2f}"
            )


if __name__ == "__main__":
    main()
