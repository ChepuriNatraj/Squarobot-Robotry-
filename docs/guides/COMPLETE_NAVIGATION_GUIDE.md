# Complete SLAM and Navigation Setup Guide
**Squarobot with ROS 2 Jazzy + Gazebo Harmonic + SLAM Toolbox + Nav2**

**Date:** January 17, 2026  
**Status:** ✅ FULLY IMPLEMENTED

---

## Table of Contents
1. [System Overview](#system-overview)
2. [Prerequisites](#prerequisites)
3. [Workflow Options](#workflow-options)
4. [Phase 1: SLAM Mapping](#phase-1-slam-mapping)
5. [Phase 2: Autonomous Navigation](#phase-2-autonomous-navigation)
6. [Phase 3: Complete SLAM + Navigation](#phase-3-complete-slam--navigation)
7. [Troubleshooting](#troubleshooting)
8. [Advanced Usage](#advanced-usage)

---

## System Overview

Your Squarobot workspace now includes three complete navigation workflows:

### Available Launch Files

| Launch File | Purpose | When to Use |
|-------------|---------|-------------|
| `simulation.launch.py` | Basic Gazebo simulation | Testing robot movement without mapping |
| `slam_simulation.launch.py` | SLAM mapping only | Creating new maps |
| `navigation.launch.py` | Navigation with existing map | Autonomous navigation with pre-built map |
| `slam_nav_simulation.launch.py` | **SLAM + Navigation** | Full autonomous navigation while mapping |

### System Architecture

```
┌────────────────────────────────────────────────────────┐
│              Gazebo Harmonic Simulation                │
│  • Robot physics and sensors                           │
│  • Differential drive control                          │
│  • Lidar sensor (360° scanning)                        │
└────────────────────────────────────────────────────────┘
                         ↓
┌────────────────────────────────────────────────────────┐
│                  ROS 2 Bridge Layer                    │
│  • /scan (LaserScan)                                   │
│  • /odom (Odometry)                                    │
│  • /cmd_vel (Twist commands)                           │
│  • /tf (Transform tree)                                │
└────────────────────────────────────────────────────────┘
                         ↓
┌────────────────────────────────────────────────────────┐
│              SLAM Toolbox (Mapping)                    │
│  • Builds occupancy grid map                           │
│  • Publishes map→odom transform                        │
│  • Loop closure detection                              │
│  • Real-time map updates                               │
└────────────────────────────────────────────────────────┘
                         ↓
┌────────────────────────────────────────────────────────┐
│              Nav2 Stack (Navigation)                   │
│  • Global planner (long-distance planning)             │
│  • Local planner (obstacle avoidance)                  │
│  • Costmap generation (local & global)                 │
│  • Behavior server (recovery behaviors)                │
└────────────────────────────────────────────────────────┘
                         ↓
┌────────────────────────────────────────────────────────┐
│                  RViz2 Visualization                   │
│  • Map display                                         │
│  • Robot model                                         │
│  • Laser scans                                         │
│  • Planned paths                                       │
│  • Goal setting interface                              │
└────────────────────────────────────────────────────────┘
```

---

## Prerequisites

### Required Packages
```bash
# Verify all dependencies are installed
ros2 pkg list | grep -E "slam_toolbox|nav2|gazebo|rviz2"
```

**Expected packages:**
- `slam_toolbox` - SLAM mapping
- `nav2_bringup` - Navigation stack
- `nav2_map_server` - Map loading/saving
- `ros_gz_bridge` - Gazebo-ROS communication
- `rviz2` - Visualization
- `robot_state_publisher` - TF publishing

### Install Missing Dependencies
```bash
sudo apt update
sudo apt install -y \
    ros-jazzy-slam-toolbox \
    ros-jazzy-nav2-bringup \
    ros-jazzy-nav2-map-server \
    ros-jazzy-navigation2 \
    ros-jazzy-nav2-rviz-plugins \
    ros-jazzy-ros-gz-bridge \
    ros-jazzy-teleop-twist-keyboard
```

---

## Workflow Options

### Option 1: Map First, Navigate Later (Recommended for First-Time Users)

**Use Case:** Creating a known environment for reliable navigation

**Steps:**
1. Run SLAM to create map → Save map
2. Use saved map for autonomous navigation

**Advantages:**
- Known map = better navigation
- Can verify map quality before navigation
- Faster replanning with static map

---

### Option 2: SLAM + Navigation Simultaneously (Advanced)

**Use Case:** Exploring unknown environments autonomously

**Steps:**
1. Launch SLAM + Nav2 together
2. Robot navigates while building map
3. Map continuously improves

**Advantages:**
- No pre-mapping required
- Adapts to dynamic environments
- Useful for exploration missions

---

## Phase 1: SLAM Mapping

**Goal:** Create a map of your environment for later navigation

### Step 1: Launch SLAM Simulation

```bash
cd ~/Final
source install/setup.bash
ros2 launch squarobot_gazebo slam_simulation.launch.py
```

**What Happens:**
- ✅ Gazebo opens with maze world
- ✅ Robot spawns after 3-second delay
- ✅ RViz opens with SLAM configuration
- ⚠️ RViz may show "Frame [map] does not exist" - This is normal!

### Step 2: Activate SLAM (New Terminal)

```bash
# Open new terminal
cd ~/Final
source install/setup.bash

# Configure SLAM node
ros2 lifecycle set /slam_toolbox configure

# Activate SLAM node
ros2 lifecycle set /slam_toolbox activate
```

**Expected Output:**
```
Transitioning successful
```

**In RViz:**
- ❌ Error disappears
- ✅ Gray "unknown" map appears
- ✅ Robot model visible

### Step 3: Verify System (New Terminal)

```bash
cd ~/Final
source install/setup.bash

# Check all transforms working
ros2 run tf2_ros tf2_echo map base_link

# Check topics publishing
ros2 topic hz /scan    # Should be ~10 Hz
ros2 topic hz /odom    # Should be ~50 Hz
ros2 topic hz /map     # Should be ~5 Hz
```

### Step 4: Teleoperate and Build Map (New Terminal)

```bash
cd ~/Final
source install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

**Keyboard Controls:**
```
   i    = Move Forward
   ,    = Move Backward
   j    = Turn Left
   l    = Turn Right
   k    = Stop
   q/z  = Increase/Decrease max speeds
```

**Mapping Tips:**
1. ✅ Drive slowly for better map quality
2. ✅ Cover all areas systematically
3. ✅ Overlap your paths for loop closure
4. ✅ Watch the map update in RViz (gray→white/black)
5. ✅ Revisit starting area to close the loop

**Map Colors in RViz:**
- **White** = Free space (robot can navigate)
- **Black** = Obstacles (walls detected)
- **Gray** = Unknown (not yet scanned)

### Step 5: Save Your Map

```bash
# New terminal
cd ~/Final
source install/setup.bash

# Save map with a meaningful name
ros2 run nav2_map_server map_saver_cli -f my_maze_map

# Verify files created
ls -lh my_maze_map.*
```

**Output:**
```
my_maze_map.pgm   # Image file (black/white/gray pixels)
my_maze_map.yaml  # Metadata (resolution, origin, thresholds)
```

**Map Files:**
- `.pgm` - Portable Gray Map image
- `.yaml` - Configuration (resolution, origin, occupied/free thresholds)

---

## Phase 2: Autonomous Navigation (With Pre-Built Map)

**Goal:** Use a saved map for autonomous navigation

### Step 1: Ensure You Have a Map

```bash
cd ~/Final
ls -lh *.pgm *.yaml

# If no map exists, go back to Phase 1!
```

### Step 2: Launch Simulation Without SLAM

```bash
cd ~/Final
source install/setup.bash
ros2 launch squarobot_gazebo simulation.launch.py
```

**Note:** This launches basic simulation without SLAM or Nav2

### Step 3: Launch Navigation Stack (New Terminal)

```bash
cd ~/Final
source install/setup.bash

# First, publish your saved map
ros2 run nav2_map_server map_server --ros-args \
  -p yaml_filename:=/home/natraj/Final/my_maze_map.yaml \
  -p use_sim_time:=True

# In another terminal, launch navigation
ros2 launch squarobot_gazebo navigation.launch.py
```

### Step 4: Open RViz (New Terminal)

```bash
cd ~/Final
source install/setup.bash
ros2 run rviz2 rviz2 -d src/squarobot_gazebo/config/nav.rviz
```

### Step 5: Set Initial Pose

1. In RViz, click **"2D Pose Estimate"** button (top toolbar)
2. Click on map where robot actually is
3. Drag to set orientation
4. Robot should align with map

### Step 6: Set Navigation Goal

1. Click **"2D Nav Goal"** or **"Nav2 Goal"** button
2. Click destination on map
3. Drag to set goal orientation
4. Robot autonomously navigates!

**What to Watch:**
- ✅ **Green path** = Global plan (overall route)
- ✅ **Yellow path** = Local plan (immediate trajectory)
- ✅ **Red circles** = Laser scan (obstacle detection)
- ✅ **Blue/purple overlays** = Costmaps (obstacle inflation)

---

## Phase 3: Complete SLAM + Navigation

**Goal:** Navigate autonomously while simultaneously building a map

**Use Case:** Exploring unknown environments, dynamic obstacles, or real-time mapping

### Step 1: Launch Complete System

```bash
cd ~/Final
source install/setup.bash
ros2 launch squarobot_gazebo slam_nav_simulation.launch.py
```

**What This Launches:**
1. ✅ Gazebo simulation
2. ✅ Robot spawning (3s delay)
3. ✅ SLAM Toolbox (mapping)
4. ✅ Nav2 Stack (navigation)
5. ✅ RViz with navigation interface

### Step 2: Activate SLAM (New Terminal)

```bash
cd ~/Final
source install/setup.bash
ros2 lifecycle set /slam_toolbox configure
ros2 lifecycle set /slam_toolbox activate
```

### Step 3: Set Initial Pose in RViz

1. Click **"2D Pose Estimate"**
2. Click where robot spawned (usually center: 0, 0)
3. Drag to set initial orientation

### Step 4: Send Navigation Goals

1. Click **"Nav2 Goal"** tool
2. Click destination on map
3. Robot navigates autonomously **while mapping!**

**Benefits:**
- Map updates as robot explores
- Can navigate to unexplored areas
- Adapts to new obstacles

### Step 5: Monitor System (Optional Terminal)

```bash
# Check Nav2 status
ros2 topic echo /navigate_to_pose/_action/feedback

# Check planner activity
ros2 topic hz /plan
ros2 topic hz /local_plan

# Check SLAM status
ros2 topic hz /map
```

### Step 6: Save Final Map

```bash
cd ~/Final
source install/setup.bash
ros2 run nav2_map_server map_saver_cli -f explored_map
```

---

## Troubleshooting

### Issue: "Frame [map] does not exist"

**Cause:** SLAM not yet activated

**Solution:**
```bash
ros2 lifecycle set /slam_toolbox configure
ros2 lifecycle set /slam_toolbox activate
```

---

### Issue: Robot doesn't move when goal is set

**Diagnostics:**
```bash
# Check if Nav2 is running
ros2 node list | grep -E "controller|planner|behavior"

# Check /cmd_vel being published
ros2 topic hz /cmd_vel

# Check for TF issues
ros2 run tf2_ros tf2_monitor
```

**Common Causes:**
1. ❌ Initial pose not set
2. ❌ Goal too close to obstacle
3. ❌ Costmap inflation radius too large
4. ❌ TF transform delays

**Solutions:**
```bash
# Set initial pose in RViz
# Try a goal in open space (white area)

# Check costmap visualization
ros2 topic echo /global_costmap/costmap --once
```

---

### Issue: Robot gets stuck or oscillates

**Cause:** Local planner having trouble with obstacles

**Solution 1:** Adjust planner parameters
```bash
# Edit nav2_params.yaml
# Increase sim_time or decrease vtheta_samples
```

**Solution 2:** Clear costmaps
```bash
ros2 service call /clear_global_costmap std_srvs/srv/Empty
ros2 service call /clear_local_costmap std_srvs/srv/Empty
```

---

### Issue: Map quality is poor

**Symptoms:**
- Wavy walls
- Duplicate walls (ghosting)
- Missing sections

**Solutions:**
1. ✅ Drive slower during mapping
2. ✅ Ensure good loop closure (revisit starting area)
3. ✅ Check lidar is working: `ros2 topic hz /scan`
4. ✅ Verify TF tree is stable: `ros2 run tf2_ros tf2_monitor`

**Edit SLAM parameters:**
```yaml
# In slam_params.yaml
resolution: 0.03  # Smaller = higher detail (but slower)
scan_buffer_size: 20  # More buffering for stability
```

---

### Issue: Robot rotates but doesn't move forward

**Check Gazebo plugin:**
```bash
# Verify pose publisher in URDF
grep -A 5 "pose-publisher" src/squarobot_urdf/urdf/squaroboturdf.gazebo
```

**Should contain:**
```xml
<plugin filename="gz-sim-pose-publisher-system" 
        name="gz::sim::systems::PosePublisher">
```

---

### Issue: "No map received"

**Check:**
```bash
# Is map being published?
ros2 topic info /map
ros2 topic hz /map

# Is SLAM active?
ros2 lifecycle get /slam_toolbox
```

---

## Advanced Usage

### Automated SLAM Activation

Add to launch file:
```python
from launch.actions import ExecuteProcess

slam_configure = ExecuteProcess(
    cmd=['ros2', 'lifecycle', 'set', '/slam_toolbox', 'configure'],
    output='screen'
)

slam_activate = ExecuteProcess(
    cmd=['ros2', 'lifecycle', 'set', '/slam_toolbox', 'activate'],
    output='screen'
)

# Add delays before these actions
```

---

### Custom Nav2 Parameters

Edit `/home/natraj/Final/src/squarobot_gazebo/config/nav2_params.yaml`:

**Key parameters to tune:**

```yaml
# Robot speed limits
max_vel_x: 0.3          # Max linear velocity (m/s)
max_vel_theta: 1.0      # Max angular velocity (rad/s)

# Costmap sizing
width: 3                # Local costmap width (m)
height: 3               # Local costmap height (m)
resolution: 0.05        # Cell size (m)

# Obstacle inflation
inflation_radius: 0.55  # How far to inflate obstacles (m)
cost_scaling_factor: 3.0  # How fast cost drops with distance

# Goal tolerances
xy_goal_tolerance: 0.2   # Position tolerance (m)
yaw_goal_tolerance: 0.3  # Orientation tolerance (rad)
```

---

### Recording and Playback

**Record navigation session:**
```bash
ros2 bag record -o my_nav_session \
  /scan /odom /cmd_vel /map /tf /tf_static
```

**Playback:**
```bash
ros2 bag play my_nav_session --clock
```

---

### Multiple Goal Waypoints

Create waypoint navigation script:
```python
# waypoint_nav.py
import rclpy
from nav2_simple_commander.robot_navigator import BasicNavigator
from geometry_msgs.msg import PoseStamped

def main():
    rclpy.init()
    navigator = BasicNavigator()
    
    waypoints = [
        create_pose(1.0, 0.0, 0.0),
        create_pose(2.0, 1.0, 1.57),
        create_pose(0.0, 0.0, 3.14),
    ]
    
    navigator.followWaypoints(waypoints)
    
    while not navigator.isTaskComplete():
        feedback = navigator.getFeedback()
        print(f"Waypoint {feedback.current_waypoint + 1}/{len(waypoints)}")
    
    print("Navigation complete!")
    
def create_pose(x, y, yaw):
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.pose.position.x = x
    pose.pose.position.y = y
    pose.pose.orientation.z = sin(yaw/2)
    pose.pose.orientation.w = cos(yaw/2)
    return pose

if __name__ == '__main__':
    main()
```

---

### Save SLAM Session for Later

**Save pose graph:**
```bash
ros2 service call /slam_toolbox/serialize_map \
  slam_toolbox/srv/SerializePoseGraph \
  "filename: '/home/natraj/Final/my_session'"
```

**Load pose graph:**
```bash
ros2 service call /slam_toolbox/deserialize_map \
  slam_toolbox/srv/DeserializePoseGraph \
  "filename: '/home/natraj/Final/my_session'"
```

---

## Performance Tips

### For Better Mapping:
1. ✅ Lower `resolution` in slam_params.yaml (0.03 instead of 0.05)
2. ✅ Increase `scan_buffer_size` for stability
3. ✅ Drive in smooth, overlapping patterns
4. ✅ Ensure good lighting (doesn't affect lidar, but helps debugging)

### For Faster Navigation:
1. ✅ Increase `controller_frequency` in nav2_params.yaml
2. ✅ Reduce `vtheta_samples` and `vx_samples`
3. ✅ Use simpler costmap layers
4. ✅ Increase `max_vel_x` (but test stability first)

### For Better Obstacle Avoidance:
1. ✅ Tune `inflation_radius` (bigger = safer but more conservative)
2. ✅ Adjust `BaseObstacle.scale` (higher = avoid obstacles more)
3. ✅ Increase local costmap size if robot gets stuck in corners

---

## Complete Command Reference

### Mapping Session
```bash
# Terminal 1: Launch SLAM
ros2 launch squarobot_gazebo slam_simulation.launch.py

# Terminal 2: Activate SLAM
ros2 lifecycle set /slam_toolbox configure
ros2 lifecycle set /slam_toolbox activate

# Terminal 3: Teleop
ros2 run teleop_twist_keyboard teleop_twist_keyboard

# Terminal 4: Save map
ros2 run nav2_map_server map_saver_cli -f my_map
```

### Navigation Session (With Map)
```bash
# Terminal 1: Simulation
ros2 launch squarobot_gazebo simulation.launch.py

# Terminal 2: Map server
ros2 run nav2_map_server map_server --ros-args \
  -p yaml_filename:=/home/natraj/Final/my_map.yaml \
  -p use_sim_time:=True

# Terminal 3: Nav2
ros2 launch squarobot_gazebo navigation.launch.py

# Terminal 4: RViz
ros2 run rviz2 rviz2 -d src/squarobot_gazebo/config/nav.rviz
```

### SLAM + Navigation Session
```bash
# Terminal 1: Launch everything
ros2 launch squarobot_gazebo slam_nav_simulation.launch.py

# Terminal 2: Activate SLAM
ros2 lifecycle set /slam_toolbox configure
ros2 lifecycle set /slam_toolbox activate

# Set goals in RViz!
```

---

## Files Created/Modified

### New Files:
1. **`launch/slam_nav_simulation.launch.py`** - Complete SLAM+Nav2 launcher
2. **`config/nav.rviz`** - RViz config with navigation panels

### Existing Files:
- `config/nav2_params.yaml` - Nav2 configuration (already existed)
- `config/slam_params.yaml` - SLAM configuration (already existed)
- `launch/slam_simulation.launch.py` - SLAM-only launch
- `launch/navigation.launch.py` - Nav2-only launch

---

## Next Steps

### 1. Create Custom Worlds
- Add more complex mazes in `worlds/`
- Test navigation in different environments

### 2. Tune Parameters
- Experiment with nav2_params.yaml
- Optimize for your robot's size and speed

### 3. Add Dynamic Obstacles
- Test recovery behaviors
- Implement obstacle detection logic

### 4. Multi-Robot Navigation
- Launch multiple robots
- Coordinate navigation

### 5. Real Robot Deployment
- Replace Gazebo topics with real sensors
- Test on hardware platform

---

## Support and Resources

### ROS 2 Navigation Documentation
- [Nav2 Official Docs](https://navigation.ros.org/)
- [SLAM Toolbox](http://wiki.ros.org/slam_toolbox)
- [Gazebo Harmonic](https://gazebosim.org/docs)

### Debugging Commands
```bash
# View all nodes
ros2 node list

# Check node info
ros2 node info /controller_server

# View all topics
ros2 topic list

# Check transform tree
ros2 run tf2_tools view_frames
evince frames*.pdf

# Monitor TF timing
ros2 run tf2_ros tf2_monitor
```

---

**Documentation Complete!**

Your workspace is now fully set up for:
- ✅ SLAM mapping
- ✅ Autonomous navigation
- ✅ Real-time exploration

**Happy Navigating! 🤖🗺️**
