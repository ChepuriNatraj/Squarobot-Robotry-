# Navigation Troubleshooting Guide

**Robot:** Squarobot Differential Drive  
**ROS 2:** Jazzy  
**Gazebo:** Harmonic  
**Date:** January 17, 2026

---

## Quick Diagnostics Checklist

Before troubleshooting, run these commands:

```bash
# 1. Check all nodes are running
ros2 node list

# 2. Check TF tree
ros2 run rqt_tf_tree rqt_tf_tree

# 3. Check for transform errors
ros2 run tf2_ros tf2_echo map odom

# 4. Verify AMCL frames
ros2 param get /amcl base_frame_id
ros2 param get /amcl odom_frame_id
ros2 param get /amcl global_frame_id

# 5. Check lifecycle manager status
ros2 lifecycle list
```

---

## Common Errors and Solutions

### 🔴 Error: "Frame [map] does not exist"

**Symptoms:**
- Empty/black RViz window
- No map visible
- Robot model missing
- Red status indicators

**Cause:** Missing map->odom transform (AMCL not running or not configured)

**Solution:**
1. Verify AMCL node is running: `ros2 node list | grep amcl`
2. Check AMCL configuration has correct frames
3. Set initial pose in RViz using "2D Pose Estimate"
4. Wait 2-3 seconds for transform to appear

---

### 🔴 Error: "Timed out waiting for transform from base_link to odom"

**Symptoms:**
- Continuous timeout messages in terminal
- Navigation doesn't start
- Map may appear but robot doesn't

**Cause:** Frame name mismatch between AMCL config and robot URDF

**Solution:**
1. Check robot's actual frame: `ros2 topic echo /tf_static --once`
2. Check AMCL config: `ros2 param get /amcl base_frame_id`
3. Update `nav2_params.yaml` amcl section:
   ```yaml
   amcl:
     ros__parameters:
       base_frame_id: "base_link"  # Must match your robot
   ```
4. Rebuild: `colcon build --packages-select squarobot_gazebo`
5. Restart launch file

---

### 🔴 Error: "Docking server failed to configure"

**Full Error:**
```
[ERROR] [docking_server]: Charging dock plugins not given!
[ERROR] [lifecycle_manager_navigation]: Failed to bring up all requested nodes. Aborting bringup.
```

**Impact:** Entire navigation stack fails to start

**Solution Option 1 (Quick Fix):**
Add to `nav2_params.yaml`:
```yaml
docking_server:
  ros__parameters:
    use_sim_time: True
    dock_plugins: []
```

**Solution Option 2 (Better):**
Remove docking_server from launch file lifecycle manager node list

---

### 🔴 Error: "Invalid frame ID 'odom' - frame does not exist"

**Symptoms:**
- Controllers can't start
- Transform errors for odom frame

**Cause:** Odometry not being published or `odom_to_tf` node not running

**Solution:**
1. Check if odom topic exists: `ros2 topic list | grep odom`
2. Check odom_to_tf node: `ros2 node list | grep odom_to_tf`
3. Verify Gazebo bridge is running: `ros2 node list | grep bridge`
4. Check odom messages: `ros2 topic hz /odom`

---

### 🔴 Error: RobotModel shows errors for all links

**Symptoms:**
- RViz RobotModel display shows red errors
- "No transform from [frame] to [frame]" messages

**Cause:** TF tree incomplete or initial pose not set

**Solution:**
1. Set initial pose using "2D Pose Estimate" in RViz
2. Check TF tree: `ros2 run rqt_tf_tree rqt_tf_tree`
3. Verify complete chain: map -> odom -> base_link -> lidar

---

### 🔴 Error: "BT Navigator plugin does not exist"

**Error Message:**
```
[FATAL] nav2_bt_navigator/NavigateToPoseNavigator with base class type
nav2_core::NavigatorBase does not exist.
```

**Cause:** Wrong plugin name format (ROS 2 Jazzy changed syntax)

**Solution:**
Update `nav2_params.yaml`:
```yaml
bt_navigator:
  ros__parameters:
    navigate_to_pose:
      plugin: "nav2_bt_navigator::NavigateToPoseNavigator"  # Use ::
```

---

### 🔴 Navigation doesn't start after setting goal

**Symptoms:**
- Goal set in RViz but robot doesn't move
- No path planning visible
- No error messages

**Possible Causes & Solutions:**

1. **Initial pose not set:**
   - Solution: Click "2D Pose Estimate" in RViz and set robot location

2. **Goal in occupied space:**
   - Solution: Set goal in clear (white) area on map

3. **AMCL not converged:**
   - Solution: Drive robot manually first to help AMCL converge
   - Check particle cloud in RViz

4. **Costmaps not updating:**
   - Solution: Check `/scan` topic is publishing
   - Verify laser scan visible in RViz

---

## Verification Steps After Launch

### Step 1: Check All Nodes Running
```bash
ros2 node list
```
Expected nodes:
- /amcl
- /bt_navigator
- /controller_server
- /planner_server
- /map_server
- /collision_monitor
- /velocity_smoother
- /lifecycle_manager_localization
- /lifecycle_manager_navigation
- /lifecycle_manager_map

### Step 2: Verify TF Tree
```bash
ros2 run rqt_tf_tree rqt_tf_tree
```
Expected chain:
```
map
 └─ odom (from AMCL)
     └─ base_link (from odom_to_tf)
         ├─ lidar_1
         ├─ left_wheel_1
         └─ right_wheel_1
```

### Step 3: Check Map Loaded
```bash
ros2 topic echo /map --once
```
Should show map data with width, height, resolution

### Step 4: Test AMCL Localization
```bash
# Publish test initial pose
ros2 topic pub --once /initialpose geometry_msgs/msg/PoseWithCovarianceStamped "
header:
  frame_id: 'map'
pose:
  pose:
    position: {x: 0.0, y: 0.0, z: 0.0}
    orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}
"

# Check if AMCL responds
ros2 topic hz /amcl/pose
```

### Step 5: Verify Navigation Ready
In RViz you should see:
- ✅ Map displayed (gray/white/black)
- ✅ Robot model visible
- ✅ Laser scan (red points)
- ✅ Global costmap (colored overlay on map)
- ✅ Local costmap (colored area around robot)
- ✅ AMCL particle cloud (green arrows)
- ✅ "Global Status: OK" in Displays panel

---

## RViz Configuration Issues

### Issue: "2D Pose Estimate" button missing

**Solution:**
1. Click `+` button in RViz toolbar
2. Select "2D Pose Estimate"

### Issue: "Nav2 Goal" button missing

**Solution:**
1. Click `+` button in RViz toolbar
2. Select "Nav2 Goal"

### Issue: Map not visible

**Check:**
1. Map display enabled in Displays panel
2. Topic is `/map`
3. Color scheme set appropriately
4. Map was loaded: `ros2 topic echo /map --once`

---

## Log Analysis

### Where to find logs:
```bash
# Latest launch logs
ls -ltr ~/.ros/log/latest/

# Specific node logs
cat ~/.ros/log/latest/amcl-*.log
cat ~/.ros/log/latest/lifecycle_manager_navigation-*.log
```

### Key log messages to look for:

**Success indicators:**
```
[map_server]: Activating
[map_io]: Read map ... X 366 map @ 0.05 m/cell
[lifecycle_manager_localization]: Managed nodes are active
[lifecycle_manager_navigation]: Managed nodes are active
```

**Failure indicators:**
```
[ERROR] Failed to change state for node
[FATAL] Failed to create navigator
[ERROR] Timed out waiting for transform
```

---

## Performance Issues

### Issue: Navigation is slow/stuttering

**Possible causes:**
1. Too many particles in AMCL (reduce max_particles)
2. High resolution costmaps (increase resolution value)
3. Too frequent controller updates (reduce controller_frequency)

**Check CPU usage:**
```bash
top -p $(pgrep -d',' ros2)
```

### Issue: Path planning takes too long

**Solution:**
Adjust planner parameters in `nav2_params.yaml`:
```yaml
planner_server:
  ros__parameters:
    expected_planner_frequency: 1.0  # Reduce if too slow
```

---

## Emergency Procedures

### Kill everything if stuck:
```bash
pkill -9 -f ros2
pkill -9 -f gz
pkill -9 gazebo
pkill -9 rviz2
```

### Reset and restart:
```bash
cd ~/Final
source install/setup.bash
ros2 launch squarobot_gazebo navigation_with_map.launch.py
```

### If workspace corrupted:
```bash
cd ~/Final
rm -rf build/ install/ log/
colcon build
source install/setup.bash
```

---

## Getting Help

### Useful debugging commands:
```bash
# See all parameters of a node
ros2 param list /amcl

# Get specific parameter value
ros2 param get /amcl base_frame_id

# See node info
ros2 node info /amcl

# Check topic publication rate
ros2 topic hz /scan

# Echo topic to see data
ros2 topic echo /odom

# List all services
ros2 service list

# Check lifecycle state
ros2 lifecycle get /amcl
```

### Check Nav2 documentation:
- https://navigation.ros.org/
- https://github.com/ros-planning/navigation2

---

**Last Updated:** January 17, 2026  
**Maintained by:** Navigation Development Team
