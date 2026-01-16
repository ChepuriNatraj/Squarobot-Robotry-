import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, AppendEnvironmentVariable, RegisterEventHandler, TimerAction
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    pkg_squarobot_gazebo = get_package_share_directory('squarobot_gazebo')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')

    # Process Xacro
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
        parameters=[{'robot_description': robot_urdf}],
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

    # Spawn Robot (with delay to ensure Gazebo is ready)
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
    
    # Delay robot spawning by 3 seconds
    delayed_spawn = TimerAction(
        period=3.0,
        actions=[create_entity]
    )

    # Bridge
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/scan@sensor_msgs/msg/LaserScan@gz.msgs.LaserScan',
                   '/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist',
                   '/odom@nav_msgs/msg/Odometry@gz.msgs.Odometry',
                   '/world/default/model/squarobot/joint_state@sensor_msgs/msg/JointState@gz.msgs.Model'],
        remappings=[('/world/default/model/squarobot/joint_state', '/joint_states')],
        output='screen'
    )
    
    # Publish odom->base_link TF from /odom odometry messages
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

    # RViz2 with SLAM config
    rviz_config_file = os.path.join(pkg_squarobot_gazebo, 'config', 'slam.rviz')
    rviz2 = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_file],
        output='screen'
    )

    return LaunchDescription([
        set_gz_resource_path,
        robot_state_publisher,
        gz_sim,
        delayed_spawn,  # Spawn robot after delay
        bridge,
        odom_to_tf,  # Publish odom->base_link TF
        static_tf_lidar,
        slam_toolbox,
        rviz2,
    ])
