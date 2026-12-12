from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    vision_node = Node(
        package='tg200_vision',
        executable='vision_publisher',
        name='vision_publisher',
        output='screen'
    )

    gripper_node = Node(
        package='tg200_gripper',
        executable='gripper_iodd',
        name='gripper_iodd',
        output='screen'
    )

    orchestrator_node = Node(
        package='tg200_orchestrator',
        executable='pick_place_node',
        name='pick_place_orchestrator',
        output='screen'
    )

    return LaunchDescription([
        vision_node,
        gripper_node,
        orchestrator_node
    ])
