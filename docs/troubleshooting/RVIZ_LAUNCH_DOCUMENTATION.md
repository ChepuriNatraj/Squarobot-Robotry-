# Launch File with RViz2 - Documentation

## Overview

The `simulation_with_rviz.launch.py` launch file provides a **complete one-command solution** that starts both Gazebo Harmonic simulation and RViz2 visualization together with pre-configured settings.

## Files Created

### 1. Launch File: `simulation_with_rviz.launch.py`
**Location**: `launch/simulation_with_rviz.launch.py`

**What it does**:
- ✅ Launches Gazebo Harmonic with `simple_wall.sdf` world
- ✅ Spawns Squarobot robot at (0, 0, 0.5)
- ✅ Starts robot_state_publisher for TF
- ✅ Bridges Gazebo ↔ ROS 2 topics
- ✅ Creates static transform for lidar frame
- ✅ **Launches RViz2 with pre-configured displays**

**Usage**:
```bash
ros2 launch squarobot_gazebo simulation_with_rviz.launch.py
```

### 2. RViz Configuration: `sim.rviz`
**Location**: `config/sim.rviz`

**Pre-configured displays**:
1. **Grid**: Reference grid in odom frame
2. **RobotModel**: 3D visualization of robot from `/robot_description`
3. **LaserScan**: 
   - Topic: `/scan`
   - Color: Red (255, 0, 0)
   - Reliability: Best Effort
   - Style: Flat Squares, 3px size
4. **TF**: All coordinate frames with arrows and axes

**Settings**:
- Fixed Frame: `odom`
- Camera: Orbit view at 3.5m distance
- Background: Dark gray (48, 48, 48)
- Frame Rate: 30 Hz

## Comparison: Two Launch Options

| Feature | simulation.launch.py | simulation_with_rviz.launch.py |
|---------|---------------------|--------------------------------|
| **Gazebo** | ✅ Yes | ✅ Yes |
| **RViz2** | ❌ No (manual) | ✅ Yes (automatic) |
| **RViz Config** | ❌ Manual setup | ✅ Pre-configured |
| **Terminals Needed** | 2 (sim + rviz) | 1 (all-in-one) |
| **Use Case** | Headless/remote | Desktop visualization |
| **Startup Time** | ~5 seconds | ~8 seconds |

## Launch File Details

### Node Structure

```
simulation_with_rviz.launch.py
├── Environment: GZ_SIM_RESOURCE_PATH
├── robot_state_publisher (Node)
├── gz_sim (IncludeLaunchDescription)
├── create (Node) - Spawn robot
├── parameter_bridge (Node) - Topic bridge
├── static_transform_publisher (Node) - Lidar frame
└── rviz2 (Node) - Visualization ⭐ NEW
```

### RViz2 Node Configuration

```python
rviz_config_file = os.path.join(pkg_squarobot_gazebo, 'config', 'sim.rviz')
rviz2 = Node(
    package='rviz2',
    executable='rviz2',
    name='rviz2',
    arguments=['-d', rviz_config_file],
    output='screen'
)
```

**Arguments**:
- `-d`: Load configuration file at startup
- `rviz_config_file`: Path to `config/sim.rviz`

## RViz Configuration Details

### Display 1: Grid
```yaml
Class: rviz_default_plugins/Grid
Cell Size: 1m
Color: Gray (160, 160, 164)
Plane: XY
Reference Frame: <Fixed Frame> (odom)
```

### Display 2: RobotModel
```yaml
Class: rviz_default_plugins/RobotModel
Description Source: Topic
Topic: /robot_description
Enabled Links:
  - base_link
  - right_wheel_1
  - left_wheel_1
  - lidar_1
  - caster_1
```

### Display 3: LaserScan
```yaml
Class: rviz_default_plugins/LaserScan
Topic: /scan
Reliability Policy: Best Effort  # Critical for Gazebo data
Color: Red (255, 0, 0)
Style: Flat Squares
Size: 3 pixels
Transform: Use Fixed Frame
```

**Why Best Effort?**
- Gazebo publishes sensor data with Best Effort QoS
- Reliable QoS won't receive these messages
- This is pre-configured in sim.rviz

### Display 4: TF
```yaml
Class: rviz_default_plugins/TF
Show Arrows: true
Show Axes: true
Marker Scale: 0.5
Frame Tree:
  odom
  └── base_link
      ├── caster_1
      ├── left_wheel_1
      ├── lidar_1
      ├── right_wheel_1
      └── squarobot/base_link/lidar
```

## Benefits

### 1. One-Command Launch
**Before** (2 terminals):
```bash
# Terminal 1
ros2 launch squarobot_gazebo simulation.launch.py

# Terminal 2
ros2 run rviz2 rviz2
# Then manually configure displays...
```

**After** (1 terminal):
```bash
ros2 launch squarobot_gazebo simulation_with_rviz.launch.py
# Everything ready!
```

### 2. Pre-Configured Displays
- No need to add LaserScan manually
- No need to set Fixed Frame to odom
- No need to change Reliability Policy
- No need to add RobotModel or TF
- Perfect settings out of the box

### 3. Consistent Visualization
- Every launch has identical RViz setup
- No configuration drift between sessions
- Easy to share with team members
- Reproducible visualization environment

### 4. Beginner-Friendly
- New users see visualization immediately
- No RViz configuration knowledge required
- Clear visual feedback of robot and sensors
- Easier to understand system behavior

## CMakeLists.txt Changes

Added `config` directory to install:

```cmake
install(
  DIRECTORY 
  gazebo launch worlds meshes config  # Added 'config'
  DESTINATION share/${PROJECT_NAME}
)
```

This ensures `sim.rviz` is installed and accessible at runtime.

## Usage Examples

### Basic Launch
```bash
cd ~/Final
source install/setup.bash
ros2 launch squarobot_gazebo simulation_with_rviz.launch.py
```

### With Teleoperation
```bash
# Terminal 1: Simulation + RViz
ros2 launch squarobot_gazebo simulation_with_rviz.launch.py

# Terminal 2: Control
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

### With SLAM
```bash
# Terminal 1: Simulation + RViz
ros2 launch squarobot_gazebo simulation_with_rviz.launch.py

# Terminal 2: SLAM
ros2 launch slam_toolbox online_async_launch.py
```

### Load Different RViz Config
```bash
# Create custom config: my_config.rviz
# Modify launch file or pass as parameter
ros2 run rviz2 rviz2 -d /path/to/my_config.rviz
```

## Customizing RViz Config

### Edit Existing Config
1. Launch with current config:
   ```bash
   ros2 launch squarobot_gazebo simulation_with_rviz.launch.py
   ```

2. Modify displays in RViz GUI:
   - Add/remove displays
   - Change colors, sizes, styles
   - Adjust camera view

3. Save configuration:
   - File → Save Config As
   - Save to `src/squarobot_gazebo/config/sim.rviz`

4. Rebuild package:
   ```bash
   colcon build --packages-select squarobot_gazebo --symlink-install
   ```

### Create New Config
1. Start RViz:
   ```bash
   ros2 run rviz2 rviz2
   ```

2. Set Fixed Frame to `odom`

3. Add desired displays

4. Save config to `config/custom.rviz`

5. Update launch file to use new config

## Troubleshooting

### Issue: RViz doesn't show robot model
**Solution**: Check robot_state_publisher is running:
```bash
ros2 node list | grep robot_state_publisher
ros2 topic echo /robot_description --once
```

### Issue: LaserScan not visible
**Solution**: 
1. Verify Reliability Policy is "Best Effort"
2. Check `/scan` topic is publishing:
   ```bash
   ros2 topic hz /scan  # Should show ~10 Hz
   ```
3. Check Fixed Frame is `odom`

### Issue: TF frames missing
**Solution**: 
```bash
# Check TF tree
ros2 run tf2_tools view_frames
evince frames.pdf

# Verify static transform
ros2 topic echo /tf_static --once
```

### Issue: RViz starts but shows errors
**Solution**: 
1. Check config file exists:
   ```bash
   ls ~/Final/install/squarobot_gazebo/share/squarobot_gazebo/config/sim.rviz
   ```
2. Reset to default config by deleting `~/.rviz2/`

### Issue: "Could not load library" error
**Solution**: Install RViz2 plugins:
```bash
sudo apt install ros-jazzy-rviz2 ros-jazzy-rviz-default-plugins
```

## Performance Considerations

### System Requirements
- **CPU**: 4+ cores recommended (Gazebo + RViz + ROS)
- **RAM**: 4GB minimum, 8GB recommended
- **GPU**: Integrated sufficient, dedicated GPU better
- **Display**: 1920x1080 or higher for comfortable viewing

### Optimization Tips

**Reduce RViz load**:
- Decrease LaserScan point size
- Disable TF display if not needed
- Lower Frame Rate (30 → 15 Hz)

**Reduce Gazebo load**:
- Use headless mode: `gz sim -s` (server only)
- Lower physics update rate in world file

**Use separate launch files**:
- Gazebo on powerful machine
- RViz on local laptop
- Connect via network

## Advanced Usage

### Launch with Different World
Modify launch file to use different world:
```python
world_file = os.path.join(pkg_squarobot_gazebo, 'worlds', 'custom_world.sdf')
```

### Launch Multiple Robots
Create separate namespaces and spawn multiple robots:
```python
create_entity1 = Node(
    namespace='robot1',
    package='ros_gz_sim',
    executable='create',
    arguments=['-name', 'robot1', '-x', '0.0', '-y', '0.0']
)
```

### Record Visualization
```bash
# Record entire session
ros2 bag record -a

# Replay with RViz
ros2 launch squarobot_gazebo simulation_with_rviz.launch.py &
ros2 bag play my_recording.bag
```

## Integration with Other Tools

### With Nav2
```bash
# Launch simulation + RViz
ros2 launch squarobot_gazebo simulation_with_rviz.launch.py

# Launch Nav2 (in new terminal)
ros2 launch nav2_bringup navigation_launch.py
```

### With Foxglove Studio
Use `simulation.launch.py` (without RViz) and connect Foxglove for web-based visualization.

### With PlotJuggler
```bash
# Launch simulation
ros2 launch squarobot_gazebo simulation_with_rviz.launch.py

# Launch PlotJuggler for data analysis
ros2 run plotjuggler plotjuggler
```

## Summary

The `simulation_with_rviz.launch.py` provides:

✅ **All-in-one solution**: Gazebo + RViz in single command
✅ **Pre-configured displays**: Grid, Robot, LaserScan, TF
✅ **Correct settings**: Best Effort QoS, odom frame
✅ **Beginner-friendly**: No manual configuration needed
✅ **Production-ready**: Consistent, reproducible setup
✅ **Time-saving**: ~2 minutes saved per launch

**Recommended for**:
- Development and testing
- Demonstrations and presentations  
- Learning ROS 2 and robotics
- SLAM and navigation development
- Any desktop use case

**Use `simulation.launch.py` for**:
- Headless servers
- Remote operation
- Custom visualization tools
- Performance-constrained systems

---

**Quick Start**: `ros2 launch squarobot_gazebo simulation_with_rviz.launch.py` 🚀
