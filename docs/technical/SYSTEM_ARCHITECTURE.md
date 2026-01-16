# System Architecture and Workflows

## Complete Navigation System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    YOUR SQUAROBOT SYSTEM                        │
│                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌────────────────┐ │
│  │   Simulation    │  │   Navigation    │  │  Visualization │ │
│  │   (Gazebo)      │→→│   (Nav2+SLAM)   │→→│    (RViz2)     │ │
│  └─────────────────┘  └─────────────────┘  └────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

---

## Workflow 1: SLAM Mapping Only

**Purpose:** Create a map for later use

```
START
  ↓
Launch: slam_simulation.launch.py
  ↓
┌─────────────────────────────────────┐
│ Gazebo Simulation                   │
│ • Robot spawns in maze              │
│ • Lidar active                      │
│ • Odometry publishing               │
└─────────────────────────────────────┘
  ↓
Activate SLAM (lifecycle commands)
  ↓
┌─────────────────────────────────────┐
│ SLAM Toolbox                        │
│ • Subscribes to /scan               │
│ • Publishes /map                    │
│ • Creates map→odom transform        │
└─────────────────────────────────────┘
  ↓
Teleoperate Robot (keyboard)
  ↓
┌─────────────────────────────────────┐
│ Map Building                        │
│ • Gray areas → White/Black          │
│ • Loop closure detects revisits     │
│ • Map updates in real-time          │
└─────────────────────────────────────┘
  ↓
Save Map (map_saver_cli)
  ↓
┌─────────────────────────────────────┐
│ Output Files                        │
│ • my_map.pgm  (image)               │
│ • my_map.yaml (metadata)            │
└─────────────────────────────────────┘
  ↓
END - Ready for Navigation!
```

**Timeline:** 5-15 minutes depending on environment complexity

---

## Workflow 2: Autonomous Navigation (Using Saved Map)

**Purpose:** Navigate to goals autonomously with a known map

```
START (requires existing map)
  ↓
Launch: simulation.launch.py
  ↓
┌─────────────────────────────────────┐
│ Basic Simulation                    │
│ • Robot in Gazebo                   │
│ • No SLAM running                   │
└─────────────────────────────────────┘
  ↓
Launch: Map Server + navigation.launch.py
  ↓
┌─────────────────────────────────────┐
│ Map Server                          │
│ • Loads my_map.yaml                 │
│ • Publishes static map to /map      │
└─────────────────────────────────────┘
  ↓
┌─────────────────────────────────────┐
│ Nav2 Stack Nodes                    │
│ • controller_server (local planner) │
│ • planner_server (global planner)   │
│ • behavior_server (recovery)        │
│ • bt_navigator (behavior trees)     │
└─────────────────────────────────────┘
  ↓
Set Initial Pose (RViz)
  ↓
Set Nav Goal (RViz)
  ↓
┌─────────────────────────────────────┐
│ Navigation Loop                     │
│ 1. Plan global path                 │
│ 2. Execute local trajectory         │
│ 3. Avoid obstacles                  │
│ 4. Reach goal                       │
└─────────────────────────────────────┘
  ↓
END - Goal Reached!
```

**Timeline:** Seconds to minutes depending on distance

---

## Workflow 3: SLAM + Navigation (Simultaneous)

**Purpose:** Explore and navigate in unknown environment

```
START
  ↓
Launch: slam_nav_simulation.launch.py
  ↓
┌──────────────────────────────────────────────────────────────┐
│ Complete System Launch                                       │
│ ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│ │   Gazebo     │  │     SLAM     │  │      Nav2        │   │
│ │  Simulation  │→→│   Toolbox    │→→│      Stack       │   │
│ └──────────────┘  └──────────────┘  └──────────────────┘   │
└──────────────────────────────────────────────────────────────┘
  ↓
Activate SLAM (lifecycle)
  ↓
Set Initial Pose (RViz)
  ↓
Set Navigation Goal (RViz)
  ↓
┌─────────────────────────────────────────────────────────────┐
│ Simultaneous Mapping & Navigation                           │
│                                                             │
│  SLAM Process          Navigation Process                  │
│  ↓                     ↓                                    │
│  Scan environment  →→  Plan path                           │
│  ↓                     ↓                                    │
│  Update map        →→  Adjust for new obstacles            │
│  ↓                     ↓                                    │
│  Detect loop       →→  Replan if needed                    │
│  ↓                     ↓                                    │
│  Refine map        →→  Execute trajectory                  │
│  ↓                     ↓                                    │
│  [Repeat]          →→  [Repeat]                            │
└─────────────────────────────────────────────────────────────┘
  ↓
(Optional) Save Map
  ↓
END - Explored Environment!
```

**Timeline:** Continuous operation, scales with environment size

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                      Gazebo Harmonic                            │
│  • Simulates robot physics                                      │
│  • Generates sensor data                                        │
│  • Responds to velocity commands                                │
└─────────────────────────────────────────────────────────────────┘
         ↓ /scan            ↓ /odom            ↑ /cmd_vel
┌──────────────────┐  ┌──────────────────┐  ┌─────────────────────┐
│  Lidar Sensor    │  │  Odometry        │  │  Velocity Commands  │
│  LaserScan msgs  │  │  nav_msgs/Odom   │  │  geometry_msgs      │
└──────────────────┘  └──────────────────┘  └─────────────────────┘
         ↓                     ↓                      ↑
┌─────────────────────────────────────────────────────────────────┐
│                     ROS 2 Topic Bridge                          │
│  • Converts Gazebo messages ↔ ROS 2 messages                   │
│  • Publishes TF transforms                                      │
└─────────────────────────────────────────────────────────────────┘
         ↓                     ↓                      ↑
┌──────────────────┐  ┌──────────────────┐  ┌─────────────────────┐
│   SLAM Toolbox   │  │  odom_to_tf.py   │  │  Nav2 Controllers   │
│  • Builds map    │  │  • Publishes     │  │  • Plans paths      │
│  • Loop closure  │  │    odom→base_link│  │  • Avoids obstacles │
│  • map→odom TF   │  │    transform     │  │  • Sends /cmd_vel   │
└──────────────────┘  └──────────────────┘  └─────────────────────┘
         ↓                     ↓                      ↓
┌─────────────────────────────────────────────────────────────────┐
│                       TF Tree (Transforms)                      │
│                                                                 │
│                          map                                    │
│                           ↓                                     │
│                          odom                                   │
│                           ↓                                     │
│                        base_link                                │
│                     ↙     ↓     ↘                               │
│            left_wheel  lidar  right_wheel                       │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│                          RViz2                                  │
│  • Displays map                                                 │
│  • Shows robot model                                            │
│  • Visualizes sensor data                                       │
│  • Provides goal setting interface                              │
└─────────────────────────────────────────────────────────────────┘
```

---

## Component Breakdown

### Core Components

| Component | Package | Purpose |
|-----------|---------|---------|
| **Gazebo Sim** | `ros_gz_sim` | Physics simulation |
| **Robot State Publisher** | `robot_state_publisher` | URDF→TF conversion |
| **Bridge** | `ros_gz_bridge` | Gazebo↔ROS2 communication |
| **odom_to_tf** | `squarobot_gazebo` | Odometry→TF transform |
| **SLAM Toolbox** | `slam_toolbox` | Mapping and localization |
| **Nav2 Stack** | `nav2_bringup` | Autonomous navigation |
| **RViz2** | `rviz2` | Visualization |

---

### Topic Flow

```
PUBLISHERS                    SUBSCRIBERS
──────────────────────────────────────────────────────────
Gazebo         →  /scan      →  SLAM Toolbox
Gazebo         →  /odom      →  odom_to_tf + Nav2
Nav2           →  /cmd_vel   →  Gazebo
SLAM Toolbox   →  /map       →  Nav2 + RViz
Nav2           →  /plan      →  RViz
Nav2           →  /local_plan→  RViz
```

---

### Transform Tree Flow

```
SLAM Toolbox publishes:     map → odom

odom_to_tf publishes:       odom → base_link

Robot State Publisher:      base_link → [wheels, lidar, etc]

Static TF:                  lidar_1 ↔ squarobot/base_link/lidar
```

**Result:** Complete chain from `map` to every robot part!

---

## Navigation Decision Tree

```
                    SET GOAL
                       ↓
            ┌──────────┴──────────┐
            │                     │
        Can reach?            Cannot reach?
            │                     │
            ↓                     ↓
    ┌───────────────┐     ┌──────────────┐
    │ Plan Global   │     │ Report       │
    │ Path          │     │ Failure      │
    └───────────────┘     └──────────────┘
            ↓
    ┌───────────────┐
    │ Execute Local │
    │ Trajectory    │
    └───────────────┘
            ↓
    ┌──────────┴──────────┐
    │                     │
Clear path?          Obstacle?
    │                     │
    ↓                     ↓
Continue         ┌─────────────────┐
    │            │ Replan or       │
    │            │ Recovery        │
    │            │ Behavior        │
    │            └─────────────────┘
    │                     ↓
    │            ┌─────────────────┐
    │            │ • Rotate        │
    │            │ • Back up       │
    │            │ • Wait          │
    │            └─────────────────┘
    │                     ↓
    └─────────────────────┘
            ↓
       Goal Reached!
```

---

## Costmap Generation Process

```
                    START
                      ↓
          ┌───────────────────────┐
          │ Static Layer          │
          │ (from saved map)      │
          └───────────────────────┘
                      ↓
          ┌───────────────────────┐
          │ Obstacle Layer        │
          │ (from /scan)          │
          └───────────────────────┘
                      ↓
          ┌───────────────────────┐
          │ Inflation Layer       │
          │ (buffer around obs)   │
          └───────────────────────┘
                      ↓
          ┌───────────────────────┐
          │ Combined Costmap      │
          │ • 0-255 cost values   │
          │ • Published to Nav2   │
          └───────────────────────┘
                      ↓
                   PLANNER
```

**Cost Values:**
- `0` = Free space (robot can go here)
- `1-252` = Inflation zone (prefer not to go)
- `253` = Inscribed (robot barely fits)
- `254` = Lethal (obstacle)
- `255` = Unknown

---

## System States

### SLAM Lifecycle States

```
UNCONFIGURED  →  configure  →  INACTIVE  →  activate  →  ACTIVE
     ↑                                                       ↓
     └───────────────── cleanup ←───────────────────────────┘
```

### Nav2 Behavior Tree States

```
                    IDLE
                     ↓
             GOAL_RECEIVED
                     ↓
              PLANNING
                ↙      ↘
         SUCCESS      FAILURE
            ↓             ↓
        EXECUTING    RECOVERY
            ↓             ↓
       COMPLETED     RETRY
```

---

## Performance Characteristics

### Typical Resource Usage

| Component | CPU % | Memory (MB) | Update Rate |
|-----------|-------|-------------|-------------|
| Gazebo | 30-50% | 500-800 | 60 Hz |
| SLAM Toolbox | 10-20% | 100-200 | 5 Hz |
| Nav2 Stack | 15-30% | 200-400 | 20 Hz |
| RViz2 | 10-20% | 300-500 | 30 Hz |
| **Total** | **65-120%** | **1100-1900 MB** | - |

### Topic Frequencies

| Topic | Rate | Bandwidth |
|-------|------|-----------|
| `/scan` | 10 Hz | ~5 KB/s |
| `/odom` | 50 Hz | ~10 KB/s |
| `/cmd_vel` | 20 Hz | ~1 KB/s |
| `/map` | 5 Hz | 50-500 KB/s |
| `/tf` | 50+ Hz | ~20 KB/s |

---

## Comparison: With vs Without Nav2

### SLAM Only (slam_simulation.launch.py)
```
Components:
✓ Gazebo
✓ SLAM Toolbox
✓ RViz (mapping view)
✗ No Nav2
✗ No autonomous navigation
✗ Manual teleop only

Use Case: Creating maps
```

### SLAM + Nav2 (slam_nav_simulation.launch.py)
```
Components:
✓ Gazebo
✓ SLAM Toolbox
✓ Nav2 Stack
✓ RViz (navigation view)
✓ Autonomous navigation
✓ Path planning
✓ Obstacle avoidance

Use Case: Autonomous exploration
```

---

This diagram-based documentation complements the detailed [COMPLETE_NAVIGATION_GUIDE.md](COMPLETE_NAVIGATION_GUIDE.md)!
