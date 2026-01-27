# Complete Guide: Frames, Transforms, and Communication Flow

**ROS 2 Jazzy | Squarobot Navigation System**  
**Last Updated:** January 27, 2026

---

## Table of Contents

1. [Overview](#overview)
2. [Understanding TF Frames](#understanding-tf-frames)
3. [Complete Frame Hierarchy](#complete-frame-hierarchy)
4. [Communication Flow](#communication-flow)
5. [Frame Publishers](#frame-publishers)
6. [When You Need Each Frame](#when-you-need-each-frame)
7. [Troubleshooting Frames](#troubleshooting-frames)
8. [Best Practices](#best-practices)

---

## Overview

The Squarobot navigation system uses a hierarchical coordinate frame system (TF tree) to track the robot's position, orientation, and sensor data in 3D space. Understanding this system is crucial for navigation, SLAM, and visualization.

### Key Concept: TF (Transform) Tree

The TF tree defines relationships between different coordinate frames:
- Each frame represents a coordinate system in 3D space
- Transforms define how to convert coordinates from one frame to another
- The tree structure ensures consistency across the entire system

---

## Understanding TF Frames

### What is a Frame?

A **frame** (or coordinate frame) is a reference point in 3D space with:
- An origin point (0, 0, 0)
- Three axes (X, Y, Z)
- An orientation (roll, pitch, yaw)

### What is a Transform?

A **transform** describes the relationship between two frames:
- Translation: How far apart are they? (x, y, z in meters)
- Rotation: How are they oriented? (quaternion or roll-pitch-yaw)

### Example:

```
odom frame is at (0, 0, 0)
base_link frame is at (2.5, 1.0, 0.05) relative to odom
                    rotated 45° around Z-axis

Transform: odom → base_link
  Translation: (2.5, 1.0, 0.05)
  Rotation: (0, 0, 0.7071, 0.7071)  # quaternion for 45° yaw
```

---

## Complete Frame Hierarchy

### Basic Simulation (simulation.launch.py, simulation_with_rviz.launch.py)

```
odom
 └─ base_link (robot body)
     ├─ left_wheel_1
     ├─ right_wheel_1
     ├─ caster_1
     └─ lidar_1
         └─ squarobot/base_link/lidar (Gazebo frame, bridged)
```

**Frame Count:** 6 frames  
**Purpose:** Basic robot movement tracking without global reference

---

### SLAM Mapping (slam_simulation.launch.py)

```
map (global reference, created by SLAM)
 └─ odom (drift-corrected by SLAM)
     └─ base_link (robot body)
         ├─ left_wheel_1
         ├─ right_wheel_1
         ├─ caster_1
         └─ lidar_1
             └─ squarobot/base_link/lidar
```

**Frame Count:** 7 frames  
**Purpose:** Create global map while exploring environment

---

### Navigation with Map (navigation_with_map.launch.py)

```
map (global reference, from saved map)
 └─ odom (drift-corrected by AMCL)
     └─ base_link (robot body)
         ├─ left_wheel_1
         ├─ right_wheel_1
         ├─ caster_1
         └─ lidar_1
             └─ squarobot/base_link/lidar
```

**Frame Count:** 7 frames  
**Purpose:** Navigate autonomously using pre-existing map

---

## Frame Descriptions

### 1. `map` Frame (Global Reference)

**Description:** World-fixed coordinate frame representing the global map.

**Properties:**
- Origin: Arbitrary fixed point in the world
- Never moves
- Globally consistent
- Used for long-term planning

**When it exists:**
- ✅ SLAM mapping (created by SLAM Toolbox)
- ✅ Navigation with map (from map_server)
- ❌ Basic simulation (not needed)

**Published by:**
- SLAM Toolbox (`slam_simulation.launch.py`, `slam_nav_simulation.launch.py`)
- AMCL (`navigation_with_map.launch.py`)

**Parent:** None (root of tree)  
**Children:** `odom`

---

### 2. `odom` Frame (Odometry Reference)

**Description:** Coordinate frame for continuous odometry, tracking robot movement from wheel encoders.

**Properties:**
- Origin: Where robot started (or last reset)
- Moves with robot (but drifts over time)
- Continuous, smooth updates (50 Hz)
- Never has discontinuous jumps
- Locally accurate, globally drifts

**When it exists:**
- ✅ ALWAYS - in all launch files

**Published by:**
- `odom_to_tf.py` node (broadcasts `odom → base_link` transform)
- Reads `/odom` topic from Gazebo's diff_drive plugin

**Parent:** `map` (if exists) or root  
**Children:** `base_link`

**Why it drifts:**
```
Time 0:  Robot moves 1m forward
         Odometry reports: 1.0m ✅

Time 10: Wheels slip 5cm while turning
         Odometry doesn't know about slip
         Reports position with 5cm error ❌

Time 20: More turns, more slip
         Error accumulates to 20cm ❌

Time 30: SLAM/AMCL corrects drift
         Updates map→odom transform
         Global position accurate again ✅
```

---

### 3. `base_link` Frame (Robot Body)

**Description:** The main coordinate frame attached to the robot's body center.

**Properties:**
- Origin: Center of robot base (between wheels)
- Moves with robot
- All sensor and actuator frames reference this
- X-axis: Forward
- Y-axis: Left
- Z-axis: Up

**When it exists:**
- ✅ ALWAYS - in all launch files

**Published by:**
- `robot_state_publisher` (publishes `base_link → wheel/sensor` transforms)
- Reads URDF/Xacro robot description

**Parent:** `odom`  
**Children:** All robot links (wheels, sensors, etc.)

---

### 4. `left_wheel_1` and `right_wheel_1` Frames

**Description:** Coordinate frames at the center of each drive wheel.

**Properties:**
- Origin: Wheel center of rotation
- Rotates with wheel
- Used by diff_drive controller

**When it exists:**
- ✅ ALWAYS

**Published by:**
- `robot_state_publisher` (from URDF joint states)

**Parent:** `base_link`  
**Children:** None

---

### 5. `caster_1` Frame

**Description:** Coordinate frame at the caster ball center.

**Properties:**
- Origin: Caster joint location
- Provides support (not driven)

**When it exists:**
- ✅ ALWAYS

**Published by:**
- `robot_state_publisher` (from URDF)

**Parent:** `base_link`  
**Children:** None

---

### 6. `lidar_1` Frame

**Description:** Coordinate frame at the lidar sensor location.

**Properties:**
- Origin: Lidar sensor center
- Z-axis: Lidar scan plane normal
- All laser scan data referenced to this frame

**When it exists:**
- ✅ ALWAYS

**Published by:**
- `robot_state_publisher` (from URDF)
- `static_transform_publisher` (bridges to Gazebo frame)

**Parent:** `base_link`  
**Children:** `squarobot/base_link/lidar` (Gazebo internal frame)

---

## Communication Flow

### Complete System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     GAZEBO HARMONIC                          │
│  ┌────────────────────────────────────────────────────┐     │
│  │  Physics Simulation                                 │     │
│  │  - Robot movement (diff_drive)                      │     │
│  │  - Sensor simulation (lidar)                        │     │
│  │  - Collision detection                              │     │
│  └────────────────────────────────────────────────────┘     │
│                           ↓                                   │
│  ┌────────────────────────────────────────────────────┐     │
│  │  Gazebo Plugins                                     │     │
│  │  - DiffDrive: reads /cmd_vel, publishes /odom      │     │
│  │  - Lidar: publishes laser scans                     │     │
│  │  - JointState: publishes joint positions            │     │
│  └────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│                   ROS-GAZEBO BRIDGE                          │
│  Bridges Gazebo topics ↔ ROS 2 topics:                      │
│  - /scan (LaserScan)                                         │
│  - /cmd_vel (Twist)                                          │
│  - /odom (Odometry)                                          │
│  - /joint_states (JointState)                                │
└─────────────────────────────────────────────────────────────┘
                           ↓
        ┌──────────────────┴──────────────────┐
        ↓                                      ↓
┌──────────────────────┐          ┌──────────────────────────┐
│  robot_state_pub     │          │    odom_to_tf.py         │
│                      │          │                          │
│  Reads:              │          │  Subscribes:             │
│  - robot_description │          │  - /odom topic           │
│  - /joint_states     │          │                          │
│                      │          │  Broadcasts TF:          │
│  Publishes TF:       │          │  - odom → base_link      │
│  - base_link → wheels│          │                          │
│  - base_link → lidar │          │  Update rate: 50 Hz      │
│  - base_link → caster│          │                          │
└──────────────────────┘          └──────────────────────────┘
        │                                      │
        └──────────────────┬──────────────────┘
                           ↓
                    ┌─────────────┐
                    │   /tf topic  │
                    │  (transforms)│
                    └─────────────┘
                           ↓
        ┌──────────────────┴──────────────────┐
        ↓                                      ↓
┌──────────────────┐              ┌──────────────────────┐
│  SLAM Toolbox    │              │   AMCL (optional)    │
│  (optional)      │              │                      │
│                  │              │  Subscribes:         │
│  Subscribes:     │              │  - /scan             │
│  - /scan         │              │  - /map              │
│  - /tf           │              │                      │
│                  │              │  Broadcasts TF:      │
│  Publishes:      │              │  - map → odom        │
│  - /map          │              │                      │
│  Broadcasts TF:  │              │  Update rate: 1-10Hz │
│  - map → odom    │              └──────────────────────┘
│                  │
│  Update rate: 5Hz│
└──────────────────┘
        │
        └──────────────────┬──────────────────┘
                           ↓
                    ┌─────────────┐
                    │  Complete   │
                    │   TF Tree   │
                    │             │
                    │  map        │
                    │   └─odom    │
                    │      └─base  │
                    │         └─... │
                    └─────────────┘
                           ↓
        ┌──────────────────┴──────────────────┐
        ↓                                      ↓
┌──────────────────┐              ┌──────────────────────┐
│     RViz2        │              │   Nav2 Stack         │
│                  │              │                      │
│  - Visualizes TF │              │  - Uses TF for:      │
│  - Displays robot│              │    * Localization    │
│  - Shows map     │              │    * Planning        │
│  - Shows scans   │              │    * Control         │
└──────────────────┘              └──────────────────────┘
```

---

## Frame Publishers

### Summary Table

| Frame Transform | Published By | Topic/Method | Update Rate | Launch Files |
|----------------|--------------|--------------|-------------|--------------|
| `base_link → wheels` | robot_state_publisher | /tf | 30 Hz | All |
| `base_link → sensors` | robot_state_publisher | /tf | 30 Hz | All |
| `odom → base_link` | odom_to_tf.py | /tf | 50 Hz | All |
| `lidar_1 ↔ gazebo_lidar` | static_transform_publisher | /tf_static | Once | All |
| `map → odom` | SLAM Toolbox | /tf | 5-10 Hz | slam_*.launch.py |
| `map → odom` | AMCL | /tf | 1-10 Hz | navigation_with_map.launch.py |

---

## When You Need Each Frame

### Decision Tree

```
Do you need to track robot position?
├─ NO:  Just testing, debugging
│       → Don't need ANY frames (unusual case)
│
└─ YES: Need odom frame
        ↓
        Do you need a map?
        ├─ NO:  Simple teleoperation, testing
        │       → Need: odom, base_link, sensors
        │       → Use: simulation.launch.py or simulation_with_rviz.launch.py
        │
        └─ YES: Need map frame
                ↓
                Do you have an existing map?
                ├─ NO:  Need to create map
                │       → Need: map (from SLAM), odom, base_link, sensors
                │       → Use: slam_simulation.launch.py
                │
                └─ YES: Have existing map
                        ↓
                        What do you want to do?
                        ├─ Just localize and navigate
                        │  → Need: map (from AMCL), odom, base_link, sensors
                        │  → Use: navigation_with_map.launch.py
                        │
                        └─ Navigate AND update map
                           → Need: map (from SLAM), odom, base_link, sensors
                           → Use: slam_nav_simulation.launch.py
```

---

## Launch Files and Frames

### simulation.launch.py

**Frames provided:**
- `odom` (root)
  - `base_link`
    - `left_wheel_1`, `right_wheel_1`, `caster_1`, `lidar_1`

**Use when:**
- Basic robot simulation
- Testing sensors
- Teleoperation without navigation
- Debugging robot behavior

**Does NOT provide:**
- ❌ Map frame
- ❌ Navigation capabilities
- ❌ SLAM mapping
- ❌ RViz (but you can launch separately)

---

### simulation_with_rviz.launch.py

**Frames provided:**
- Same as simulation.launch.py
- `odom` → `base_link` → sensors

**Use when:**
- Visualization needed
- Testing with real-time visual feedback
- Debugging TF tree
- Sensor data visualization

**Includes:**
- ✅ RViz2 with sim.rviz config
- ✅ Robot model display
- ✅ LaserScan visualization
- ✅ TF tree display

---

### slam_simulation.launch.py

**Frames provided:**
- `map` (root, from SLAM Toolbox)
  - `odom`
    - `base_link`
      - sensors

**Use when:**
- Creating a new map
- First-time environment exploration
- Manual teleoperation for mapping

**Includes:**
- ✅ SLAM Toolbox (async)
- ✅ RViz with SLAM config
- ✅ Map building in real-time

**Note:** Requires lifecycle activation:
```bash
ros2 lifecycle set /slam_toolbox configure
ros2 lifecycle set /slam_toolbox activate
```

---

### navigation_with_map.launch.py

**Frames provided:**
- `map` (root, from map_server + AMCL)
  - `odom`
    - `base_link`
      - sensors

**Use when:**
- Autonomous navigation with existing map
- Production navigation
- Best performance (pre-built map)

**Includes:**
- ✅ map_server (loads saved map)
- ✅ AMCL (localization)
- ✅ Complete Nav2 stack
- ✅ RViz with navigation config

---

## Troubleshooting Frames

### Common Issues

#### Issue 1: "Frame [odom] does not exist"

**Symptoms:**
- RViz shows error
- Can't visualize robot in odom frame
- Topics work but no transforms

**Cause:**
- `odom_to_tf.py` node not running
- `/odom` topic not being published

**Solution:**
```bash
# Check if odom_to_tf is running
ros2 node list | grep odom_to_tf

# Check if /odom topic exists
ros2 topic echo /odom

# Restart with correct launch file
ros2 launch squarobot_gazebo simulation_with_rviz.launch.py
```

---

#### Issue 2: "Frame [map] does not exist"

**Symptoms:**
- RViz error when trying to use map frame
- Navigation won't start
- Can't set initial pose

**Cause:**
- No mapping or localization node running
- Using wrong launch file

**Solution:**
```bash
# For SLAM:
ros2 launch squarobot_gazebo slam_simulation.launch.py
# Then activate:
ros2 lifecycle set /slam_toolbox configure
ros2 lifecycle set /slam_toolbox activate

# For navigation with existing map:
ros2 launch squarobot_gazebo navigation_with_map.launch.py
```

---

#### Issue 3: Transform timeout errors

**Symptoms:**
```
Lookup would require extrapolation into the future
Transform timeout for odom → base_link
```

**Causes:**
- Clock synchronization issues
- Node not using sim_time correctly
- TF buffer too small

**Solution:**
```bash
# Check if all nodes use sim_time
ros2 param list /odom_to_tf | grep use_sim_time
# Should show: use_sim_time

# Check TF tree
ros2 run tf2_tools view_frames
# Opens PDF showing complete tree

# Verify transforms are being published
ros2 run tf2_ros tf2_echo odom base_link
```

---

#### Issue 4: Multiple transform publishers conflict

**Symptoms:**
```
TF_REPEATED_DATA ignoring data with redundant timestamp
Warning: TF buffer filled
```

**Cause:**
- Two nodes publishing same transform
- Old process still running

**Solution:**
```bash
# Kill all gazebo/ros processes
killall gz
killall ruby
pkill -f ros2

# Restart fresh
ros2 launch squarobot_gazebo simulation_with_rviz.launch.py
```

---

### Diagnostic Commands

```bash
# 1. View complete TF tree
ros2 run tf2_tools view_frames
# Creates frames_*.pdf with visual tree

# 2. Check specific transform
ros2 run tf2_ros tf2_echo <source_frame> <target_frame>
# Example: ros2 run tf2_ros tf2_echo odom base_link

# 3. List all frames
ros2 run tf2_ros tf2_monitor

# 4. Check transform rate
ros2 topic hz /tf

# 5. View TF buffer
ros2 topic echo /tf --once

# 6. Check which node publishes a transform
ros2 run tf2_ros tf2_monitor | grep -A 5 "base_link"
```

---

## Best Practices

### 1. Frame Naming Conventions

**DO:**
- ✅ Use lowercase with underscores: `base_link`, `left_wheel_1`
- ✅ Be descriptive: `lidar_1` not `sensor1`
- ✅ Follow ROS conventions: `map`, `odom`, `base_link`

**DON'T:**
- ❌ Use spaces or special characters
- ❌ Start with numbers: `1_wheel`
- ❌ Use inconsistent naming

---

### 2. Transform Update Rates

**Guidelines:**
- Fast-moving frames (robot, sensors): 30-50 Hz
- Slow-moving frames (map corrections): 1-10 Hz
- Static frames: Publish once with /tf_static

**Example:**
```python
# Fast: odom → base_link (from wheel encoders)
update_rate = 50  # Hz

# Slow: map → odom (from SLAM/AMCL)
update_rate = 5   # Hz

# Static: sensor → link (fixed mount)
use /tf_static topic
```

---

### 3. Clock Synchronization

**Always use simulation time in all nodes:**

```python
Node(
    package='my_package',
    executable='my_node',
    parameters=[{'use_sim_time': True}],  # CRITICAL!
)
```

**Why:**
- Gazebo publishes on simulated clock
- Mismatch causes transform timeout errors
- All nodes must use same time source

---

### 4. Frame Tree Structure

**Correct:**
```
map (if exists)
 └─ odom
     └─ base_link
         └─ sensors
```

**Incorrect:**
```
map
 └─ base_link (WRONG! Skip odom)
     └─ odom  (WRONG! Inverted)
```

**Why odom is in the middle:**
- `map → odom`: Corrects drift (discontinuous)
- `odom → base_link`: Smooth motion (continuous)
- Separates global correction from local tracking

---

### 5. Debugging Workflow

**Step-by-step frame debugging:**

1. **Check topics exist:**
   ```bash
   ros2 topic list | grep -E "(odom|cmd_vel|scan|tf)"
   ```

2. **Check nodes running:**
   ```bash
   ros2 node list
   ```

3. **View TF tree:**
   ```bash
   ros2 run tf2_tools view_frames
   ```

4. **Test specific transform:**
   ```bash
   ros2 run tf2_ros tf2_echo map base_link
   ```

5. **Check for errors:**
   ```bash
   ros2 topic echo /rosout | grep -i error
   ```

---

## Summary

### Key Takeaways

1. **TF Tree is hierarchical**: `map → odom → base_link → sensors`

2. **Three critical frames:**
   - `map`: Global reference (optional, for navigation)
   - `odom`: Continuous tracking (always needed)
   - `base_link`: Robot body (always needed)

3. **Two types of publishers:**
   - `robot_state_publisher`: Robot internal transforms (from URDF)
   - `odom_to_tf.py`: Odometry transform (from encoder data)

4. **Frame purposes:**
   - `map`: Global planning, drift correction
   - `odom`: Local planning, smooth motion
   - `base_link`: Sensor data integration

5. **When to use each:**
   - Basic sim: Need `odom`
   - SLAM: Need `odom` + `map` (from SLAM)
   - Navigation: Need `odom` + `map` (from AMCL)

---

## Quick Reference Card

| Need | Frames | Launch File |
|------|--------|-------------|
| **Test robot** | odom, base_link | simulation_with_rviz.launch.py |
| **Create map** | map, odom, base_link | slam_simulation.launch.py |
| **Navigate** | map, odom, base_link | navigation_with_map.launch.py |

**Always remember:**
- `odom` is ALWAYS needed for any robot movement
- `map` is ONLY needed for mapping or navigation
- All frames form a single connected tree (no loops!)

---

**Documentation maintained by:** ROS 2 Navigation Team  
**Last updated:** January 27, 2026  
**Status:** ✅ Production Ready
