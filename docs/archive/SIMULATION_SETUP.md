# Squarobot Gazebo Simulation Setup

## Overview
This package provides a complete Gazebo Harmonic simulation environment for the Squarobot robot in the `simple_wall.sdf` world. The simulation includes full sensor integration, differential drive control, and ROS 2 bridge functionality.

## Package Structure
```
squarobot_gazebo/
├── CMakeLists.txt              # Build configuration
├── package.xml                 # Package dependencies
├── gazebo/                     # Robot description files
│   ├── squaroboturdf.xacro    # Main robot URDF/Xacro file
│   ├── squaroboturdf.gazebo   # Gazebo-specific plugins and properties
│   ├── squaroboturdf.trans    # Transform definitions
│   └── materials.xacro        # Material definitions
├── launch/                     # Launch files
│   ├── simulation.launch.py   # Main simulation launch file (Gazebo Harmonic)
│   └── gazebo.launch.py       # Legacy Gazebo Classic launch file
├── worlds/                     # World files
│   └── simple_wall.sdf        # Wall maze environment
└── meshes/                     # 3D mesh files
    ├── base_link.stl
    ├── right_wheel_1.stl
    ├── left_wheel_1.stl
    ├── lidar_1.stl
    └── caster_1.stl
```

## Features

### Robot Configuration
- **Differential Drive**: Two independently controlled wheels
- **Caster Wheel**: Free-rotating support wheel for stability
- **Lidar Sensor**: 720-sample 360° laser scanner (YDLidar X4)
- **Odometry**: Real-time pose estimation
- **Joint State Publishing**: All joint positions published to ROS

### Gazebo Harmonic Integration
- **Physics System**: Realistic physics simulation
- **Sensors System**: GPU-accelerated lidar with Ogre2 rendering
- **Scene Broadcaster**: Visual feedback in Gazebo GUI
- **User Commands**: Interactive robot control

### World Environment
- **simple_wall.sdf**: Indoor maze with multiple walls
- Bricks and wood material walls
- Suitable for SLAM and navigation testing

## Launch Files

### simulation.launch.py (Recommended)
Primary launch file for Gazebo Harmonic simulation with the simple_wall world.

**What it does**:
1. Processes robot URDF from Xacro files
2. Sets up Gazebo resource paths for mesh loading
3. Launches Gazebo Harmonic with `simple_wall.sdf`
4. Spawns robot at position (0, 0, 0.5)
5. Bridges Gazebo topics to ROS 2
6. Publishes robot state and transforms

**Usage**:
```bash
ros2 launch squarobot_gazebo simulation.launch.py
```

## ROS 2 Topics

### Published Topics
- `/scan` (sensor_msgs/msg/LaserScan): Lidar scan data
- `/odom` (nav_msgs/msg/Odometry): Robot odometry
- `/joint_states` (sensor_msgs/msg/JointState): Joint positions
- `/tf` (tf2_msgs/msg/TFMessage): Transform tree
- `/tf_static` (tf2_msgs/msg/TFMessage): Static transforms

### Subscribed Topics
- `/cmd_vel` (geometry_msgs/msg/Twist): Velocity commands for robot control

## Frame IDs
- `odom`: Odometry frame (world reference)
- `base_link`: Robot base frame
- `lidar_1`: Expected lidar frame in ROS
- `squarobot/base_link/lidar`: Actual lidar frame from Gazebo
- `right_wheel_1`, `left_wheel_1`: Wheel frames
- `caster_1`: Caster wheel frame

**Note**: A static transform publisher bridges `lidar_1` ↔ `squarobot/base_link/lidar` for compatibility.

## Dependencies

### Runtime Dependencies (in package.xml)
- `robot_state_publisher`: Publishes robot description to TF
- `xacro`: Processes URDF/Xacro files
- `ros_gz_sim`: Gazebo Harmonic launcher
- `ros_gz_bridge`: Bridges Gazebo ↔ ROS 2 topics
- `tf2_ros`: Transform broadcasting

### Build Dependencies
- `ament_cmake`: CMake build system for ROS 2

## Building the Package

```bash
cd ~/Final
colcon build --packages-select squarobot_gazebo --symlink-install
source install/setup.bash
```

## Running the Simulation

### Basic Launch
```bash
source ~/Final/install/setup.bash
ros2 launch squarobot_gazebo simulation.launch.py
```

### Teleoperation
In a new terminal:
```bash
source ~/Final/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

Control the robot using keyboard:
- `i`: Move forward
- `k`: Stop
- `,`: Move backward
- `j`: Turn left
- `l`: Turn right
- `u/o/m/.`: Diagonal movements

### Visualization in RViz
```bash
ros2 run rviz2 rviz2
```

Add displays:
1. **Fixed Frame**: Set to `odom`
2. **LaserScan**: Topic `/scan`, Reliability: Best Effort
3. **RobotModel**: Topic `/robot_description`
4. **TF**: Show all transforms

## Robot Specifications

### Physical Dimensions
- **Base**: 0.134m wheel separation
- **Wheels**: 0.035m radius, 0.025m width
- **Caster**: 0.015m radius sphere
- **Lidar**: Mounted on top of base_link

### Sensor Specifications
- **Lidar Range**: 0.05m to 20.0m
- **Lidar Resolution**: 720 samples (0.5° angular resolution)
- **Lidar FOV**: 360° (±π radians)
- **Update Rate**: 10 Hz

### Physics Parameters
- **Wheel Friction**: μ1=1.0, μ2=1.0
- **Caster Friction**: μ1=0.1, μ2=0.1
- **Joint Dynamics**: Damping=0.1, Friction=0.1
- **Collision Geometry**: Primitive shapes (cylinders, spheres)

## Gazebo Plugins

### DiffDrive System
```xml
<gz:system name="gz::sim::systems::DiffDrive">
  <left_joint>left_wheel</left_joint>
  <right_joint>right_wheel</right_joint>
  <wheel_separation>0.134</wheel_separation>
  <wheel_radius>0.035</wheel_radius>
  <odom_publish_frequency>50</odom_publish_frequency>
  <topic>/cmd_vel</topic>
  <odom_topic>/odom</odom_topic>
</gz:system>
```

### JointStatePublisher System
```xml
<gz:system name="gz::sim::systems::JointStatePublisher">
  <topic>/joint_states</topic>
</gz:system>
```

### GPU Lidar Sensor
```xml
<sensor name="gpu_lidar" type="gpu_lidar">
  <topic>/scan</topic>
  <update_rate>10</update_rate>
  <lidar>
    <scan>
      <horizontal>
        <samples>720</samples>
        <min_angle>-3.14</min_angle>
        <max_angle>3.14</max_angle>
      </horizontal>
    </scan>
    <range>
      <min>0.05</min>
      <max>20.0</max>
    </range>
  </lidar>
</sensor>
```

## World Configuration

### simple_wall.sdf Features
- Ground plane: 100m × 100m
- Wall structures with collision detection
- Directional lighting (sun)
- Multiple room layout for navigation testing

### System Plugins in World
```xml
<plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics">
<plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors">
  <render_engine>ogre2</render_engine>
</plugin>
<plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands">
<plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster">
```

## Troubleshooting

### Issue: Robot not visible in Gazebo
**Solution**: Check that meshes directory is installed and GZ_SIM_RESOURCE_PATH is set correctly.
```bash
echo $GZ_SIM_RESOURCE_PATH
# Should include path to install/squarobot_gazebo/share
```

### Issue: Lidar not visible in RViz
**Solution**: 
1. Set Fixed Frame to `odom` in RViz
2. Set LaserScan Reliability Policy to "Best Effort"
3. Verify static transform is running: `ros2 run tf2_ros tf2_echo lidar_1 squarobot/base_link/lidar`

### Issue: Robot bouncing or unstable
**Solution**: 
- Collision geometries use primitive shapes (cylinders, spheres) for stability
- Caster friction set to 0.1 for proper rolling
- Avoid spawning robot at z=0.0, use z=0.5 for safe initialization

### Issue: No cmd_vel response
**Solution**: 
1. Check bridge is running: `ros2 topic list | grep cmd_vel`
2. Verify DiffDrive plugin loaded in Gazebo logs
3. Test with: `ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}}"`

### Issue: Build errors with missing files
**Solution**: Ensure all directories are in CMakeLists.txt:
```cmake
install(DIRECTORY gazebo launch worlds meshes DESTINATION share/${PROJECT_NAME})
```

## Comparison with squarobot_urdf Package

| Feature | squarobot_urdf | squarobot_gazebo |
|---------|----------------|------------------|
| World | empty.sdf | simple_wall.sdf |
| Package Reference | squarobot_urdf | squarobot_gazebo |
| URDF Location | urdf/ | gazebo/ |
| Launch File | gz_sim.launch.py | simulation.launch.py |
| Use Case | Basic testing | Navigation/SLAM |

## Migration from squarobot_urdf

If you were using `squarobot_urdf`, this package provides:
1. **Self-contained**: All files in one package (no cross-package dependencies)
2. **Complex World**: Wall maze instead of empty world
3. **Same Robot**: Identical robot description and sensors
4. **Same Topics**: Compatible with existing ROS nodes

To switch from squarobot_urdf to squarobot_gazebo:
```bash
# Old
ros2 launch squarobot_urdf simulation.launch.py

# New
ros2 launch squarobot_gazebo simulation.launch.py
```

## Future Enhancements

- [ ] Add camera sensor for visual SLAM
- [ ] Include IMU sensor for better odometry
- [ ] Create multiple world files (office, warehouse, outdoor)
- [ ] Add RViz configuration file
- [ ] Implement SLAM launch file with Nav2 integration
- [ ] Add robot description parameters for easy customization

## References

- [Gazebo Harmonic Documentation](https://gazebosim.org/docs/harmonic)
- [ros_gz GitHub](https://github.com/gazebosim/ros_gz)
- [ROS 2 URDF Tutorial](https://docs.ros.org/en/jazzy/Tutorials/Intermediate/URDF/URDF-Main.html)
- [YDLidar X4 Specifications](http://www.ydlidar.com/products/view/6.html)

## License
TODO: Add license information

## Maintainer
TODO: Add maintainer information

## Contributing
TODO: Add contribution guidelines
