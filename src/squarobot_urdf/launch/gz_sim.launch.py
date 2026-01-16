import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, AppendEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    pkg_squarobot_urdf = get_package_share_directory('squarobot_urdf')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')

    # Process Xacro
    xacro_file = os.path.join(pkg_squarobot_urdf, 'urdf', 'squaroboturdf.xacro')
    robot_description_config = xacro.process_file(xacro_file)
    robot_urdf = robot_description_config.toxml()

    # Set Gazebo resource path to find meshes
    # Adds the parent directory of this package's share directory to GZ_SIM_RESOURCE_PATH
    # This allows Gazebo to find resources like package://squarobot_urdf/meshes/...
    set_gz_resource_path = AppendEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=os.path.join(pkg_squarobot_urdf, '..')
    )

    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{'robot_description': robot_urdf}],
        output='screen'
    )

    # Gazebo Sim (Harmonic)
    world_file = os.path.join(pkg_squarobot_urdf, 'worlds', 'empty.sdf')
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': f'-r {world_file}'}.items(),
    )

    # Spawn Robot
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

    # Bridge
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/scan@sensor_msgs/msg/LaserScan@gz.msgs.LaserScan',
                   '/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist',
                   '/odom@nav_msgs/msg/Odometry@gz.msgs.Odometry',
                   '/world/empty/model/squarobot/joint_state@sensor_msgs/msg/JointState@gz.msgs.Model'],
        remappings=[('/world/empty/model/squarobot/joint_state', '/joint_states')],
        output='screen'
    )

    # Static transform to fix lidar frame_id
    # Gazebo publishes with frame 'squarobot/base_link/lidar', RViz expects 'lidar_1'
    static_tf_lidar = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        arguments=['0', '0', '0', '0', '0', '0', 'lidar_1', 'squarobot/base_link/lidar'],
        output='screen'
    )

    return LaunchDescription([
        set_gz_resource_path,
        robot_state_publisher,
        gz_sim,
        create_entity,
        bridge,
        static_tf_lidar,
    ])
