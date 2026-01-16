import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, RegisterEventHandler
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.event_handlers import OnProcessExit
from launch_ros.actions import Node

def generate_launch_description():
    pkg_squarobot_urdf = get_package_share_directory('squarobot_urdf')

    # Path to the Gazebo Launch file
    gz_sim_launch = os.path.join(pkg_squarobot_urdf, 'launch', 'gz_sim.launch.py')
    
    # Path to RViz config
    rviz_config_path = os.path.join(pkg_squarobot_urdf, 'config', 'sim.rviz')

    # Include Gazebo Launch
    # This will generate the robot description, spawn the robot, and start the bridge
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gz_sim_launch)
    )

    # Launch RViz
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_path],
    )

    return LaunchDescription([
        gz_sim,
        rviz_node,
    ])
