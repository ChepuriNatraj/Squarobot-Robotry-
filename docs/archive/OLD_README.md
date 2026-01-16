# Squarobot Navigation System

ROS 2 Jazzy + Gazebo Harmonic autonomous navigation robot with SLAM mapping.

---

## Quick Start

### 1. SLAM + Autonomous Navigation (Recommended)

```bash
# Terminal 1: Launch everything
cd ~/Final
source install/setup.bash
ros2 launch squarobot_gazebo slam_nav_simulation.launch.py

# Terminal 2: Activate SLAM
cd ~/Final
source install/setup.bash
ros2 lifecycle set /slam_toolbox configure
ros2 lifecycle set /slam_toolbox activate
```

**In RViz:**
- Set "2D Pose Estimate" (click where robot is)
- Set "Nav2 Goal" (click destination)
- Robot navigates autonomously! 🤖

---

### 2. Basic Simulation (No Navigation)

```bash
cd ~/Final
source install/setup.bash
ros2 launch squarobot_gazebo simulation.launch.py
```

---

### 3. SLAM Mapping Only

```bash
# Terminal 1
cd ~/Final
source install/setup.bash
ros2 launch squarobot_gazebo slam_simulation.launch.py

# Terminal 2
ros2 lifecycle set /slam_toolbox configure
ros2 lifecycle set /slam_toolbox activate

# Terminal 3 - Drive robot
ros2 run teleop_twist_keyboard teleop_twist_keyboard

# Terminal 4 - Save map
ros2 run nav2_map_server map_saver_cli -f maps/my_map
```

---

## Workspace Structure

```
Final/
├── README.md                    ← You are here
├── docs/                        ← All documentation
│   ├── NAVIGATION_DOCS_INDEX.md (start here)
│   └── QUICK_START_NAVIGATION.md
├── maps/                        ← Saved maps
│   ├── my_maze_map.pgm
│   └── my_maze_map.yaml
├── src/
│   ├── squarobot_gazebo/
│   │   ├── launch/
│   │   │   ├── slam_nav_simulation.launch.py  [SLAM + Nav2]
│   │   │   ├── slam_simulation.launch.py      [SLAM only]
│   │   │   ├── navigation.launch.py           [Nav2 only]
│   │   │   ├── simulation.launch.py           [Basic sim]
│   │   │   └── simulation_with_rviz.launch.py [Sim + RViz]
│   │   ├── config/
│   │   │   ├── nav2_params.yaml
│   │   │   ├── slam_params.yaml
│   │   │   ├── nav.rviz
│   │   │   └── slam.rviz
│   │   └── worlds/
│   │       └── simple_wall.sdf
│   └── squarobot_urdf/
├── build/
├── install/
└── log/
```

---

## Available Launch Files

| Launch File | Purpose |
|-------------|---------|
| **slam_nav_simulation.launch.py** | ⭐ Complete SLAM + Navigation |
| slam_simulation.launch.py | SLAM mapping only |
| navigation.launch.py | Nav2 with existing map |
| simulation.launch.py | Basic Gazebo simulation |
| simulation_with_rviz.launch.py | Simulation + RViz |

---

## Common Commands

**Build:**
```bash
cd ~/Final
colcon build
```

**Source:**
```bash
source install/setup.bash
```

**Save Map:**
```bash
ros2 run nav2_map_server map_saver_cli -f maps/my_map
```

**Check System:**
```bash
ros2 node list
ros2 topic list
ros2 run tf2_ros tf2_monitor
```

---

## Documentation

All detailed documentation is in the `docs/` folder:

- **Start Here:** [docs/NAVIGATION_DOCS_INDEX.md](docs/NAVIGATION_DOCS_INDEX.md)
- **Quick Reference:** [docs/QUICK_START_NAVIGATION.md](docs/QUICK_START_NAVIGATION.md)
- **Complete Guide:** [docs/COMPLETE_NAVIGATION_GUIDE.md](docs/COMPLETE_NAVIGATION_GUIDE.md)
- **Technical Details:** [docs/SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md)

---

## System Requirements

- ROS 2 Jazzy
- Gazebo Harmonic
- Nav2
- SLAM Toolbox

---

**Ready to navigate! 🚀**
