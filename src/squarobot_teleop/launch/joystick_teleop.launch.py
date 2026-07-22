import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg_teleop = get_package_share_directory('squarobot_teleop')
    default_config = os.path.join(pkg_teleop, 'config', 'joystick.yaml')

    config_file_arg = DeclareLaunchArgument(
        'config_file',
        default_value=default_config,
        description='Path to the joystick/teleop_twist_joy parameters file'
    )

    device_id_arg = DeclareLaunchArgument(
        'device_id',
        default_value='0',
        description='Index of the joystick device under /dev/input/js<N>'
    )

    joy_node = Node(
        package='joy',
        executable='joy_node',
        name='joy_node',
        parameters=[
            LaunchConfiguration('config_file'),
            {'device_id': LaunchConfiguration('device_id')},
        ],
        output='screen'
    )

    teleop_twist_joy_node = Node(
        package='teleop_twist_joy',
        executable='teleop_node',
        name='teleop_twist_joy_node',
        parameters=[LaunchConfiguration('config_file')],
        output='screen'
    )

    return LaunchDescription([
        config_file_arg,
        device_id_arg,
        joy_node,
        teleop_twist_joy_node,
    ])
