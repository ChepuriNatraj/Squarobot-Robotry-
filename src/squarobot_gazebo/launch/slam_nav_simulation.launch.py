#!/usr/bin/env python3
"""
Complete SLAM + Navigation Launch File
Launches Gazebo simulation with SLAM and Nav2 for autonomous navigation
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    IncludeLaunchDescription,
    AppendEnvironmentVariable,
    TimerAction,
    DeclareLaunchArgument
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import xacro


def generate_launch_description():
    pkg_squarobot_gazebo = get_package_share_directory('squarobot_gazebo')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')

    # Launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='True')
    
    # Process Xacro for robot description
    xacro_file = os.path.join(pkg_squarobot_gazebo, 'gazebo', 'squaroboturdf.xacro')
    robot_description_config = xacro.process_file(xacro_file)
    robot_urdf = robot_description_config.toxml()

    # Set Gazebo resource path
    set_gz_resource_path = AppendEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=os.path.join(pkg_squarobot_gazebo, '..')
    )

    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{'robot_description': robot_urdf, 'use_sim_time': True}],
        output='screen'
    )

    # Gazebo Sim
    world_file = os.path.join(pkg_squarobot_gazebo, 'worlds', 'simple_wall.sdf')
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': f'-r {world_file}'}.items(),
    )

    # Spawn Robot (delayed to ensure Gazebo is ready)
    create_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-name', 'squarobot',
                   '-topic', 'robot_description',
                   '-x', '0.0',
                   '-y', '0.0',
                   '-z', '0.5'],
        output='screen'
    )
    
    delayed_spawn = TimerAction(
        period=3.0,
        actions=[create_entity]
    )

    # Bridge for Gazebo topics
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/scan@sensor_msgs/msg/LaserScan@gz.msgs.LaserScan',
            '/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist',
            '/odom@nav_msgs/msg/Odometry@gz.msgs.Odometry',
            '/world/default/model/squarobot/joint_state@sensor_msgs/msg/JointState@gz.msgs.Model'
        ],
        remappings=[
            ('/world/default/model/squarobot/joint_state', '/joint_states')
        ],
        parameters=[{'use_sim_time': True}],
        output='screen'
    )
    
    # Odometry to TF broadcaster
    odom_to_tf = Node(
        package='squarobot_gazebo',
        executable='odom_to_tf.py',
        name='odom_to_tf',
        parameters=[{'use_sim_time': True}],
        output='screen'
    )

    # Static transform for lidar
    static_tf_lidar = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        arguments=['0', '0', '0', '0', '0', '0', 'lidar_1', 'squarobot/base_link/lidar'],
        parameters=[{'use_sim_time': True}],
        output='screen'
    )

    # SLAM Toolbox
    slam_params_file = os.path.join(pkg_squarobot_gazebo, 'config', 'slam_params.yaml')
    slam_toolbox = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[slam_params_file, {'use_sim_time': True}]
    )

    # Nav2 Parameters
    nav2_params_file = os.path.join(pkg_squarobot_gazebo, 'config', 'nav2_params.yaml')
    
    # Nav2 Bringup (includes all navigation nodes)
    nav2_bringup = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup_dir, 'launch', 'navigation_launch.py')
        ),
        launch_arguments={
            'params_file': nav2_params_file,
            'use_sim_time': 'True',
            'use_docking': 'False'
        }.items()
    )

    # RViz2 with Navigation config
    rviz_config_file = os.path.join(pkg_squarobot_gazebo, 'config', 'nav.rviz')
    rviz2 = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_file],
        parameters=[{'use_sim_time': True}],
        output='screen'
    )

    return LaunchDescription([
        # Declare launch arguments
        DeclareLaunchArgument('use_sim_time', default_value='True'),
        
        # Launch components
        set_gz_resource_path,
        robot_state_publisher,
        gz_sim,
        delayed_spawn,
        bridge,
        odom_to_tf,
        static_tf_lidar,
        slam_toolbox,
        nav2_bringup,  # Nav2 stack
        rviz2,
    ])
