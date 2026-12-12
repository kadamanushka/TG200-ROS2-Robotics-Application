class PickPlaceSequence:

    def __init__(self, motion_controller):
        self.motion = motion_controller

    def get_sequence(self, target_pose):
        approach = self.motion.create_approach_pose(target_pose)
        lift = self.motion.create_lift_pose(target_pose)
        retreat = self.motion.create_retreat_pose(target_pose)

        return [
            ("HOME", None),
            ("PRE_GRASP", approach),
            ("GRASP", target_pose),
            ("CLOSE_GRIPPER", None),
            ("VERIFY_GRIP", None),
            ("LIFT", lift),
            ("PLACE", None),
            ("OPEN_GRIPPER", None),
            ("RETREAT", retreat),
            ("COMPLETE", None),
        ]
