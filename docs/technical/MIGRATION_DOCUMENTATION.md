# Squarobot URDF Migration to Gazebo Harmonic - Documentation

This document summarizes all the modifications and files created during the migration of the Squarobot URDF from Gazebo Classic to Gazebo Harmonic (Sim).

---

## 1. URDF Modifications

### File: `src/squarobot_urdf/urdf/squaroboturdf.xacro`

**Changes:**
- Updated all mesh file paths from `file://$(find squarobot_urdf)/meshes/...` to `package://squarobot_urdf/meshes/...`
- This ensures compatibility with Gazebo Harmonic's resource resolution system
- Affected meshes:
  - `base_link.stl`
  - `right_wheel_1.stl`
  - `left_wheel_1.stl`
  - `lidar_1.stl`
  - `caster_1.stl`

**Joint Updates:**
- Added `<limit effort="100" velocity="100"/>` to both wheel joints (`right_wheel` and `left_wheel`)
- Added `<dynamics damping="0.1" friction="0.1"/>` to enable proper torque application in Gazebo
- This fixes the issue where wheels would only rotate ~180 degrees and stop

---

## 2. Gazebo Configuration Changes

### File: `src/squarobot_urdf/urdf/squaroboturdf.gazebo`

**Removed:**
- Old Gazebo Classic plugin: `libgazebo_ros_control.so`
- Old Gazebo Classic ray sensor plugin: `libgazebo_ros_ray_sensor.so`
- Old differential drive plugin: `libgazebo_ros_diff_drive.so`

**Added Gazebo Harmonic Native Plugins:**

1. **DiffDrive System** (in the main `<gazebo>` block):
   ```xml
   <plugin filename="gz-sim-diff-drive-system" name="gz::sim::systems::DiffDrive">
     <left_joint>left_wheel</left_joint>
     <right_joint>right_wheel</right_joint>
     <wheel_separation>0.134</wheel_separation>
     <wheel_radius>0.035</wheel_radius>
     <odom_publish_frequency>50</odom_publish_frequency>
     <topic>/cmd_vel</topic>
     <odom_topic>/odom</odom_topic>
     <frame_id>odom</frame_id>
     <child_frame_id>base_link</child_frame_id>
   </plugin>
   ```
   - Replaces the old ROS plugin
   - Publishes to `/cmd_vel` for velocity commands
   - Publishes odometry to `/odom`

2. **JointStatePublisher System**:
   ```xml
   <plugin filename="gz-sim-joint-state-publisher-system" name="gz::sim::systems::JointStatePublisher">
   </plugin>
   ```
   - Publishes joint states so RViz can display wheel transforms correctly

3. **GPU Lidar Sensor** (replacing old ray sensor):
   ```xml
   <sensor name="lidar" type="gpu_lidar">
     <always_on>true</always_on>
     <visualize>true</visualize>
     <topic>/scan</topic>
     <frame_id>lidar_1</frame_id>
     <update_rate>10</update_rate>
     <!-- Configuration details... -->
   </sensor>
   ```
   - Uses GPU acceleration for better performance
   - Publishes directly to `/scan` topic
   - Includes proper `frame_id` for RViz integration

**Physics Properties:**
- Changed `<self_collide>true</self_collide>` to `false` for:
  - `base_link`
  - `right_wheel_1`
  - `left_wheel_1`
- Prevents internal mesh collision issues that would lock wheel rotation

---

## 3. World Configuration

### File: `src/squarobot_urdf/worlds/empty.sdf` (NEW)

Created a new Gazebo Harmonic SDF world file with:

**Required Plugins:**
1. **Physics System**: `gz-sim-physics-system`
   - Handles simulation physics
2. **User Commands System**: `gz-sim-user-commands-system`
   - Enables GUI interaction
3. **Scene Broadcaster System**: `gz-sim-scene-broadcaster-system`
   - Broadcasts scene updates
4. **Sensors System**: `gz-sim-sensors-system` (CRITICAL)
   - Without this, sensors will not publish data
   - Configured with: `<render_engine>ogre2</render_engine>`

**World Contents:**
- Directional sun light
- Ground plane (flat 100x100m)

---

## 4. Launch Files

### File: `src/squarobot_urdf/launch/gz_sim.launch.py` (MODIFIED)

**Actions:**
1. **AppendEnvironmentVariable**: Sets `GZ_SIM_RESOURCE_PATH`
   - Allows Gazebo to find meshes using `package://` URIs
2. **Robot State Publisher**: Publishes TF tree from URDF
3. **Gazebo Sim Include**: Launches Gazebo with custom world file
4. **Create Entity Node**: Spawns robot from robot_description topic
5. **ROS-Gazebo Bridge**: Connects Gazebo topics to ROS 2

**Bridge Configuration:**
```python
bridge = Node(
    package='ros_gz_bridge',
    executable='parameter_bridge',
    arguments=[
        '/scan@sensor_msgs/msg/LaserScan@gz.msgs.LaserScan',
        '/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist',
        '/odom@nav_msgs/msg/Odometry@gz.msgs.Odometry',
        '/world/empty/model/squarobot/joint_state@sensor_msgs/msg/JointState@gz.msgs.Model'
    ],
    remappings=[('/world/empty/model/squarobot/joint_state', '/joint_states')],
    output='screen'
)
```

**Bridged Topics:**
- `/scan` (Gazebo) ↔ `/scan` (ROS 2): LaserScan data
- `/cmd_vel` (ROS 2) ↔ `/cmd_vel` (Gazebo): Velocity commands
- `/odom` (Gazebo) ↔ `/odom` (ROS 2): Odometry
- `/world/empty/model/squarobot/joint_state` (Gazebo) ↔ `/joint_states` (ROS 2): Joint states

### File: `src/squarobot_urdf/launch/simulation.launch.py` (NEW)

**Purpose:** Single command to launch the entire simulation

**Includes:**
- `gz_sim.launch.py` (all simulation components)
- RViz with pre-configured display

**Usage:**
```bash
ros2 launch squarobot_urdf simulation.launch.py
```

---

## 5. RViz Configuration

### File: `src/squarobot_urdf/config/sim.rviz` (NEW)

**Pre-configured for Gazebo Harmonic:**

**Fixed Frame:** `odom`

**Displays:**
1. **Grid**: Ground reference grid
2. **RobotModel**: Visualizes robot from `/robot_description` topic
3. **LaserScan**: Displays /scan data
   - **Color**: Red (255, 25, 0)
   - **Size**: 5 pixels
   - **Reliability Policy: Best Effort** (KEY FIX)
     - Gazebo bridges default to Best Effort
     - RViz defaults to Reliable
     - Mismatch caused laser to not display
     - Setting to Best Effort resolves this

**View Configuration:**
- Orbit view with 3.5m distance
- Pitch: 0.5 radians
- Yaw: 4.0 radians
- Initial viewing angle captures entire robot

---

## 6. CMakeLists.txt Update

### File: `src/squarobot_urdf/CMakeLists.txt`

**Added:** `worlds` directory to the install command

```cmake
install(
  DIRECTORY config launch meshes urdf worlds
  DESTINATION share/${PROJECT_NAME}
)
```

This ensures all necessary resources are installed and accessible.

---

## 7. Key Migration Insights

### Why These Changes Were Necessary:

1. **Gazebo Classic vs Harmonic Architecture**
   - Classic: ROS plugins run inside Gazebo (libgazebo_ros_*.so)
   - Harmonic: Native "Systems" in simulator + external Bridge for ROS

2. **Mesh Path Resolution**
   - Gazebo Harmonic requires `package://` URIs
   - Requires `GZ_SIM_RESOURCE_PATH` environment variable setup

3. **Sensor Publishing**
   - Gazebo Harmonic sensors need the Sensors System plugin in the world
   - Without it, sensors compile but never execute

4. **Bridge Configuration**
   - Topic names in Gazebo are scoped (e.g., `/world/empty/model/squarobot/...`)
   - Bridge remappings needed to expose to ROS 2 at standard names

5. **Wheel Rotation Issue**
   - Continuous joints in Gazebo Harmonic need explicit limits
   - Self-collision detection on overlapping mesh geometries prevented rotation

6. **LaserScan Visibility in RViz**
   - Reliability policy mismatch between Gazebo (Best Effort) and RViz (Reliable)
   - Solution: Set LaserScan display to Best Effort in RViz config

---

## 8. Build and Launch Instructions

### Build:
```bash
colcon build --symlink-install
source install/setup.bash
```

### Launch Everything:
```bash
ros2 launch squarobot_urdf simulation.launch.py
```

### Launch Components Separately:
```bash
# Only Gazebo simulation
ros2 launch squarobot_urdf gz_sim.launch.py

# RViz only (if Gazebo already running)
rviz2 -d install/squarobot_urdf/share/squarobot_urdf/config/sim.rviz
```

### Verify Topics:
```bash
# List all topics
ros2 topic list

# View laser scan data
ros2 topic echo /scan

# View odometry
ros2 topic echo /odom

# Send velocity commands
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5, y: 0, z: 0}, angular: {x: 0, y: 0, z: 0}}"
```

---

## 9. Summary of Files

| File | Status | Purpose |
|------|--------|---------|
| `urdf/squaroboturdf.xacro` | Modified | Mesh paths + joint limits |
| `urdf/squaroboturdf.gazebo` | Modified | Harmonic plugins + sensor config |
| `worlds/empty.sdf` | Created | Gazebo world with required systems |
| `launch/gz_sim.launch.py` | Modified | Gazebo + Bridge configuration |
| `launch/simulation.launch.py` | Created | Combined Gazebo + RViz launcher |
| `config/sim.rviz` | Created | Pre-configured RViz display |
| `CMakeLists.txt` | Modified | Added worlds directory |

---

## 10. Troubleshooting

| Issue | Solution |
|-------|----------|
| "Unable to find file with URI" | Check `GZ_SIM_RESOURCE_PATH` in launch file |
| No transform for wheels in RViz | Ensure `JointStatePublisher` plugin is active |
| /scan topic not visible | Check Bridge is running; verify topic names match |
| Laser not visible in RViz | Set LaserScan display to "Best Effort" reliability |
| Wheels only rotate 180° | Verify joint `<limit>` and `<dynamics>` tags present |
| Robot floating in air | Increase spawn height or check gravity settings |

---

**Migration Complete!** Your robot is now fully operational in Gazebo Harmonic with ROS 2 integration.
