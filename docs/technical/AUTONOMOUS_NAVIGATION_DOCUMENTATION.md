# Autonomous Navigation System Documentation

**Date:** January 17, 2026  
**ROS 2 Version:** Jazzy  
**Gazebo Version:** Harmonic  

## Overview

This document describes the complete autonomous navigation system implementation for the Squarobot differential drive robot, including both real-time SLAM + Navigation and navigation with pre-saved maps.

---

## System Components

### 1. Launch Files

#### a) `slam_nav_simulation.launch.py`
**Purpose:** Real-time SLAM mapping combined with autonomous navigation  
**Location:** `src/squarobot_gazebo/launch/slam_nav_simulation.launch.py`

**Components Launched:**
- Gazebo Harmonic simulation with Squarobot robot
- SLAM Toolbox (lifecycle-managed for mapping)
- Nav2 navigation stack (full autonomous navigation)
- odom_to_tf node (TF tree completion)
- RViz with navigation visualization (`nav.rviz`)

**Usage:**
```bash
cd ~/Final
source install/setup.bash
ros2 launch squarobot_gazebo slam_nav_simulation.launch.py
```

**Post-Launch Steps:**
1. Activate SLAM Toolbox:
   ```bash
   ros2 lifecycle set /slam_toolbox configure
   ros2 lifecycle set /slam_toolbox activate
   ```
2. Set initial pose in RViz using "2D Pose Estimate"
3. Drive robot or set navigation goals to build map
4. Save map when complete:
   ```bash
   ros2 run nav2_map_server map_saver_cli -f ~/Final/my_maze_map
   ```

---

#### b) `navigation_with_map.launch.py`
**Purpose:** Autonomous navigation using a pre-saved map (no real-time mapping)  
**Location:** `src/squarobot_gazebo/launch/navigation_with_map.launch.py`

**Components Launched:**
- Gazebo Harmonic simulation
- Map Server (loads saved .pgm/.yaml map files)
- Lifecycle Manager (for map server management)
- Nav2 navigation stack
- odom_to_tf node
- RViz with navigation visualization

**Key Configuration:**
```python
map_yaml_file = '/home/natraj/Final/my_maze_map.yaml'
```

**Usage:**
```bash
cd ~/Final
source install/setup.bash
ros2 launch squarobot_gazebo navigation_with_map.launch.py
```

**Post-Launch Steps:**
1. Set initial robot pose in RViz using "2D Pose Estimate"
2. Set navigation goal using "Nav2 Goal" tool
3. Robot will autonomously navigate to goal

---

### 2. Configuration Files

#### a) `nav2_params.yaml`
**Location:** `src/squarobot_gazebo/config/nav2_params.yaml`

**Critical ROS 2 Jazzy Configuration Updates:**

##### Issue 1: BT Navigator Plugin Names
**Problem:** Plugin registration failed with error:
```
[FATAL] Failed to create navigator id navigate_to_pose. 
Exception: According to the loaded plugin descriptions the class 
nav2_bt_navigator/NavigateToPoseNavigator with base class type 
nav2_core::NavigatorBase does not exist.
```

**Solution:** Changed plugin name format from forward slash to double colon:
```yaml
bt_navigator:
  ros__parameters:
    navigators: ['navigate_to_pose', 'navigate_through_poses']
    navigate_to_pose:
      plugin: "nav2_bt_navigator::NavigateToPoseNavigator"  # Changed from /
    navigate_through_poses:
      plugin: "nav2_bt_navigator::NavigateThroughPosesNavigator"  # Changed from /
```

##### Issue 2: Planner Server Plugin Name
**Problem:** Planner server crashed on startup:
```
[ERROR] nav2_navfn_planner/NavfnPlanner does not exist
```

**Solution:** Updated planner plugin name to use double colon:
```yaml
planner_server:
  ros__parameters:
    planner_plugins: ["GridBased"]
    GridBased:
      plugin: "nav2_navfn_planner::NavfnPlanner"  # Changed from /
```

##### Issue 3: Collision Monitor Configuration
**Problem:** Collision monitor failed to initialize:
```
[ERROR] parameter 'observation_sources' is not initialized
```

**Solution:** Added complete collision_monitor configuration:
```yaml
collision_monitor:
  ros__parameters:
    use_sim_time: True
    base_frame_id: "base_link"
    odom_frame_id: "odom"
    cmd_vel_in_topic: "cmd_vel_smoothed"
    cmd_vel_out_topic: "cmd_vel"
    state_topic: "collision_monitor_state"
    transform_tolerance: 0.2
    source_timeout: 1.0
    base_shift_correction: True
    stop_pub_timeout: 2.0
    
    polygons: ["PolygonStop"]
    PolygonStop:
      type: "circle"
      radius: 0.3
      action_type: "stop"
      min_points: 4
      visualize: True
      polygon_pub_topic: "polygon_stop"
    
    observation_sources: ["scan"]
    scan:
      type: "scan"
      topic: "/scan"
      min_height: 0.15
      max_height: 2.0
      enabled: True
```

##### Issue 4: Velocity Smoother Configuration
**Problem:** Velocity smoother required explicit configuration.

**Solution:** Added velocity_smoother parameters:
```yaml
velocity_smoother:
  ros__parameters:
    use_sim_time: True
    smoothing_frequency: 20.0
    scale_velocities: False
    feedback: "OPEN_LOOP"
    max_velocity: [0.3, 0.0, 1.0]
    min_velocity: [-0.3, 0.0, -1.0]
    max_accel: [2.5, 0.0, 3.2]
    max_decel: [-2.5, 0.0, -3.2]
    odom_topic: "odom"
    odom_duration: 0.1
    deadband_velocity: [0.0, 0.0, 0.0]
    velocity_timeout: 1.0
```

---

### 3. Map Files

#### Map File Structure
**Location:** `~/Final/` (root directory)

**Files:**
- `my_maze_map.yaml` - Map metadata and parameters
- `my_maze_map.pgm` - Occupancy grid image data

**Map Metadata Example:**
```yaml
image: my_maze_map.pgm
mode: trinary
resolution: 0.050000
origin: [-5.762000, -8.862000, 0.000000]
negate: 0
occupied_thresh: 0.65
free_thresh: 0.196
```

**Important:** Initial documentation suggested using `~/Final/maps/` directory, but maps were actually saved to `~/Final/` root. The `navigation_with_map.launch.py` was updated to reflect correct path.

---

## Troubleshooting History

### Error 1: Map File Not Found
**Error Message:**
```
[ERROR] Failed to load map yaml file: /home/natraj/Final/maps/my_maze_map.yaml
```

**Cause:** Launch file pointed to non-existent `maps/` subdirectory

**Fix:** Updated `navigation_with_map.launch.py` map path:
```python
# Changed from:
map_yaml_file = os.path.join(home_dir, 'Final', 'maps', 'my_maze_map.yaml')

# To:
map_yaml_file = os.path.join(home_dir, 'Final', 'my_maze_map.yaml')
```

### Error 2: BT Navigator Plugin Registration Failure
**Error Message:**
```
[FATAL] Failed to create navigator id navigate_to_pose.
Exception: According to the loaded plugin descriptions the class 
nav2_bt_navigator/NavigateToPoseNavigator with base class type 
nav2_core::NavigatorBase does not exist.
```

**Cause:** ROS 2 Jazzy requires `::` separator instead of `/` for plugin names

**Fix:** Updated plugin names in `nav2_params.yaml` (see Configuration section above)

### Error 3: Duplicate Navigator ID Registration
**Error Message:**
```
[FATAL] Failed to create navigator id navigate_to_pose. 
Exception: ID [ComputePathToPose] already registered
```

**Cause:** Missing explicit navigator plugin configuration in bt_navigator section

**Fix:** Added navigators list with plugin definitions to bt_navigator configuration

### Error 4: Docking Server Configuration Failure (Critical)
**Error Message:**
```
[ERROR] [docking_server]: Charging dock plugins not given!
[ERROR] [docking_server]: An error occurred while getting the dock plugins!
[ERROR] [lifecycle_manager_navigation]: Failed to change state for node: docking_server
[ERROR] [lifecycle_manager_navigation]: Failed to bring up all requested nodes. Aborting bringup.
```

**Cause:** The `docking_server` node was included in Nav2 navigation stack but lacked required dock plugin configuration. This caused the entire navigation lifecycle manager to abort, preventing all navigation nodes from starting.

**Impact:** Complete navigation stack failure - no controllers, planners, or navigation functionality available.

**Fix:** 
1. Added minimal `docking_server` configuration to `nav2_params.yaml`:
```yaml
docking_server:
  ros__parameters:
    use_sim_time: True
    controller_frequency: 50.0
    dock_plugins: []  # Empty list since docking not used
```

2. **Better solution:** Modified `navigation_with_map.launch.py` to launch Nav2 nodes individually, excluding `docking_server` from lifecycle manager since it's not needed for basic navigation.

### Error 5: RViz Frame Error - "Frame [map] does not exist"
**Error Message:**
```
[ERROR] Frame [map] does not exist
Global Status: Error
Fixed Frame: Frame [map] does not exist
```

**Symptoms:**
- Black/empty RViz window
- No map visible
- Robot model not displayed
- Red error indicators in RViz Displays panel

**Cause:** Missing `map -> odom` transform. The map_server publishes the map, but without localization (AMCL), there's no transform connecting the map frame to the robot's odometry frame.

**Fix:** Added AMCL (Adaptive Monte Carlo Localization) node to launch file:
```python
# AMCL - Localization node (provides map->odom transform)
amcl = Node(
    package='nav2_amcl',
    executable='amcl',
    name='amcl',
    output='screen',
    parameters=[nav2_params_file]
)
```

### Error 6: AMCL Transform Timeout - Frame Mismatch
**Error Message:**
```
[INFO] [local_costmap.local_costmap]: Timed out waiting for transform from base_link to odom
tf error: Invalid frame ID "odom" passed to canTransform argument target_frame - frame does not exist
[INFO] [global_costmap.global_costmap]: Timed out waiting for transform from base_link to map
tf error: Invalid frame ID "map" passed to canTransform argument target_frame - frame does not exist
```

**Symptoms:**
- AMCL node running but not publishing map->odom transform
- Setting "2D Pose Estimate" in RViz had no effect
- Continuous transform timeout errors even after attempting initialization
- Map frame never appears in TF tree

**Root Cause:** AMCL was configured with default frame `base_footprint`, but the Squarobot URDF uses `base_link` as the robot base frame.

**Diagnosis Commands:**
```bash
# Check AMCL frame configuration
ros2 param get /amcl base_frame_id  # Showed: base_footprint (WRONG)
ros2 param get /amcl odom_frame_id  # Showed: odom (correct)
ros2 param get /amcl global_frame_id  # Showed: map (correct)

# Check actual robot frames
ros2 topic echo /tf_static --once  # Showed: base_link is used (not base_footprint)

# Check if map->odom transform exists
ros2 run tf2_ros tf2_echo map odom  # Failed: Invalid frame ID "map"
```

**Fix:** Added AMCL configuration to `nav2_params.yaml` with correct frame names:
```yaml
amcl:
  ros__parameters:
    use_sim_time: True
    base_frame_id: "base_link"      # Changed from default base_footprint
    odom_frame_id: "odom"
    global_frame_id: "map"
    robot_model_type: "nav2_amcl::DifferentialMotionModel"
    # ... additional AMCL parameters
```

**Resolution Steps:**
1. Rebuild workspace: `colcon build --packages-select squarobot_gazebo`
2. Source: `source install/setup.bash`
3. Relaunch: `ros2 launch squarobot_gazebo navigation_with_map.launch.py`
4. Set initial pose in RViz using "2D Pose Estimate" tool
5. Map frame now appears and navigation works correctly

---

## ROS 2 Jazzy Migration Notes

### Key Differences from Earlier ROS 2 Versions

1. **Plugin Name Format:**
   - Old: `package_name/ClassName`
   - New: `package_name::ClassName`
   - Applies to: planner_server, controller_server, bt_navigator, behavior_server

2. **Explicit Navigator Configuration:**
   - ROS 2 Jazzy requires explicit navigator plugin definitions
   - Must define both navigate_to_pose and navigate_through_poses

3. **Collision Monitor:**
   - Requires complete observation_sources configuration
   - Must define polygons for collision zones
   - Needs explicit scan topic mapping

4. **Velocity Smoother:**
   - Now requires explicit configuration parameters
   - Must define max/min velocities and accelerations

---

## Workspace Organization

### Directory Structure
```
~/Final/
├── docs/                                    # Documentation files
│   ├── AUTONOMOUS_NAVIGATION_DOCUMENTATION.md
│   ├── LIDAR_FIX_DOCUMENTATION.md
│   ├── MIGRATION_DOCUMENTATION.md
│   ├── ROBOT_BOUNCING_FIX_DOCUMENTATION.md
│   └── SLAM_MAPPING_FIX_DOCUMENTATION.md
├── src/
│   └── squarobot_gazebo/
│       ├── launch/
│       │   ├── simulation.launch.py         # Basic Gazebo simulation
│       │   ├── slam_nav_simulation.launch.py # SLAM + Navigation
│       │   └── navigation_with_map.launch.py # Navigation with saved map
│       ├── config/
│       │   ├── nav2_params.yaml            # Navigation parameters
│       │   ├── slam_params.yaml            # SLAM parameters
│       │   ├── nav.rviz                    # Navigation visualization
│       │   └── slam.rviz                   # SLAM visualization
│       └── src/
│           └── odom_to_tf.py               # TF broadcaster node
├── my_maze_map.yaml                         # Saved map metadata
└── my_maze_map.pgm                          # Saved map image
```

---

## Build and Rebuild Process

After any configuration changes:
```bash
cd ~/Final
colcon build --packages-select squarobot_gazebo
source install/setup.bash
```

---

## Navigation Workflow

### Workflow A: Create New Map with Navigation
1. Launch SLAM + Navigation system:
   ```bash
   ros2 launch squarobot_gazebo slam_nav_simulation.launch.py
   ```

2. Activate SLAM Toolbox:
   ```bash
   ros2 lifecycle set /slam_toolbox configure
   ros2 lifecycle set /slam_toolbox activate
   ```

3. Set initial pose in RViz (2D Pose Estimate)

4. Navigate or teleoperate to build map

5. Save completed map:
   ```bash
   ros2 run nav2_map_server map_saver_cli -f ~/Final/my_maze_map
   ```

### Workflow B: Navigate with Existing Map
1. Ensure map files exist in `~/Final/`

2. Launch navigation with map:
   ```bash
   ros2 launch squarobot_gazebo navigation_with_map.launch.py
   ```

3. Set initial robot pose (2D Pose Estimate in RViz)

4. Set navigation goal (Nav2 Goal in RViz)

5. Robot autonomously navigates to goal

---

## RViz Tools for Navigation

### 2D Pose Estimate
- **Purpose:** Set initial robot position on map
- **Usage:** Click tool → Click robot position → Drag to set orientation
- **Critical:** Must set before navigation to align map and robot frames

### Nav2 Goal
- **Purpose:** Set destination for autonomous navigation
- **Usage:** Click tool → Click destination → Drag to set goal orientation
- **Result:** Green global path, yellow local path, robot navigates autonomously

### Visualization Displays
- **Map:** Shows occupancy grid (white=free, black=occupied, gray=unknown)
- **Global Costmap:** Long-range planning obstacles
- **Local Costmap:** Short-range dynamic obstacle avoidance
- **Robot Footprint:** Circular collision boundary (0.3m radius)
- **Laser Scan:** Real-time lidar data
- **TF Tree:** Transform relationships (map→odom→base_link→lidar)

---

## Known Issues and Solutions

### Issue: "Transform timeout" errors
**Solution:** Ensure odom_to_tf node is running (converts /odom messages to TF)

### Issue: Robot doesn't move after setting goal
**Solution:** 
1. Check initial pose was set correctly
2. Verify goal is in free space (white area on map)
3. Check cmd_vel topic: `ros2 topic echo /cmd_vel`

### Issue: Navigation aborts immediately
**Solution:**
1. Check costmap configuration (robot not in obstacle)
2. Verify planner found valid path (green line in RViz)
3. Check controller_server logs for errors

---

## Testing and Validation

### Successful Launch Indicators
✅ All lifecycle nodes start without errors  
✅ Map loads successfully (map_server log shows resolution and dimensions)  
✅ Both costmaps (global and local) initialize  
✅ BT Navigator, Planner, Controller servers activate  
✅ RViz displays map, robot, and laser scan  

### Navigation Success Indicators
✅ Green global path appears from robot to goal  
✅ Yellow local path updates dynamically  
✅ Robot moves smoothly toward goal  
✅ Robot avoids obstacles (if present)  
✅ Robot reaches goal and stops  

---

## Additional Resources

- **Nav2 Documentation:** https://navigation.ros.org/
- **SLAM Toolbox:** https://github.com/SteveMacenski/slam_toolbox
- **ROS 2 Jazzy:** https://docs.ros.org/en/jazzy/

---

## Summary of Changes Made in This Session

### Critical Fixes
1. ✅ Fixed `nav2_params.yaml` bt_navigator plugin names (`::` format)
2. ✅ Fixed `nav2_params.yaml` planner_server plugin name
3. ✅ Added collision_monitor complete configuration
4. ✅ Added velocity_smoother configuration
5. ✅ Created `navigation_with_map.launch.py` for saved map navigation
6. ✅ Fixed map file path from `~/Final/maps/` to `~/Final/`
7. ✅ **Fixed docking_server error by excluding it from lifecycle management**
8. ✅ **Launched navigation nodes individually to avoid docking server issues**
9. ✅ **Added AMCL localization node for map->odom transform**
10. ✅ **Fixed AMCL frame mismatch (base_footprint → base_link)**
11. ✅ **Complete AMCL configuration added to nav2_params.yaml**
12. ✅ Rebuilt workspace successfully
13. ✅ Organized documentation into `docs/` directory

### Key Lessons Learned

**1. Frame Name Consistency is Critical**
- Always verify robot's actual base frame name matches AMCL/Nav2 configuration
- Use `ros2 topic echo /tf_static` to confirm frame names
- Default Nav2 parameters assume `base_footprint`, but many robots use `base_link`

**2. Localization is Required for Map-Based Navigation**
- Map server alone doesn't provide robot localization
- AMCL (or SLAM Toolbox in localization mode) is essential for `map -> odom` transform
- Without localization, RViz shows "Frame [map] does not exist" error

**3. Initial Pose Must Be Set**
- AMCL requires explicit initial pose via "2D Pose Estimate" in RViz
- Publish to `/initialpose` topic with `geometry_msgs/msg/PoseWithCovarianceStamped`
- Without initial pose, AMCL won't start publishing map->odom transform

**4. Lifecycle Manager Dependencies**
- Single node failure in lifecycle manager aborts entire stack
- Exclude unnecessary nodes (like docking_server) if not configured
- Launch nodes individually for better error isolation

**5. ROS 2 Jazzy Plugin Naming**
- Must use `::` separator, not `/` for plugin class names
- Example: `nav2_bt_navigator::NavigateToPoseNavigator`
- This applies to all Nav2 plugins

### Verification Commands

Check system status:
```bash
# Verify AMCL is running and configured correctly
ros2 node list | grep amcl
ros2 param get /amcl base_frame_id
ros2 param get /amcl odom_frame_id
ros2 param get /amcl global_frame_id

# Check TF tree
ros2 run tf2_ros tf2_echo map odom
ros2 run rqt_tf_tree rqt_tf_tree

# Verify map is loaded
ros2 topic echo /map --once

# Check lifecycle managers
ros2 lifecycle list

# Monitor navigation status
ros2 topic echo /amcl/particle_cloud --once
ros2 topic hz /amcl/pose
```

---

**Last Updated:** January 17, 2026  
**Status:** Fully Functional ✅  
**Navigation Type:** Map-Based with AMCL Localization
