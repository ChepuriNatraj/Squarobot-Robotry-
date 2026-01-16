# Quick Start - SLAM and Navigation

## 🚀 Fast Track Guide

### Option 1: SLAM Mapping (Create a Map)

```bash
# Terminal 1
cd ~/Final && source install/setup.bash
ros2 launch squarobot_gazebo slam_simulation.launch.py

# Terminal 2
cd ~/Final && source install/setup.bash
ros2 lifecycle set /slam_toolbox configure
ros2 lifecycle set /slam_toolbox activate

# Terminal 3
cd ~/Final && source install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
# Drive around with i,j,k,l keys

# Terminal 4 (after exploring)
cd ~/Final && source install/setup.bash
ros2 run nav2_map_server map_saver_cli -f my_map
```

---

### Option 2: SLAM + Autonomous Navigation (Best!)

```bash
# Terminal 1 - Launch everything
cd ~/Final && source install/setup.bash
ros2 launch squarobot_gazebo slam_nav_simulation.launch.py

# Terminal 2 - Activate SLAM
cd ~/Final && source install/setup.bash
ros2 lifecycle set /slam_toolbox configure
ros2 lifecycle set /slam_toolbox activate
```

**Then in RViz:**
1. Click "2D Pose Estimate" → Set robot initial position
2. Click "Nav2 Goal" → Set destination
3. Watch robot navigate autonomously while building map!

---

## 📋 Keyboard Shortcuts (Teleop)

```
i = Forward
, = Backward  
j = Turn Left
l = Turn Right
k = Stop

q = Increase speeds
z = Decrease speeds
```

---

## 🔍 Quick Diagnostics

```bash
# Check if everything is running
ros2 node list

# Check topics
ros2 topic list | grep -E "scan|odom|map|cmd_vel"

# Check transforms
ros2 run tf2_ros tf2_echo map base_link

# View topic rates
ros2 topic hz /scan    # Should be ~10 Hz
ros2 topic hz /odom    # Should be ~50 Hz
ros2 topic hz /map     # Should be ~5 Hz
```

---

## ⚠️ Common Issues

### "Frame [map] does not exist"
```bash
ros2 lifecycle set /slam_toolbox configure
ros2 lifecycle set /slam_toolbox activate
```

### Robot doesn't move to goal
1. Set "2D Pose Estimate" first in RViz
2. Make sure goal is in free (white) space
3. Check: `ros2 topic hz /cmd_vel`

### Poor map quality
- Drive slower
- Overlap your paths
- Return to starting point for loop closure

---

## 📁 Files You'll Create

- `my_map.pgm` - Map image file
- `my_map.yaml` - Map metadata

---

## 🎯 Pro Tips

1. **For better maps:** Drive slowly and systematically
2. **For navigation:** Set initial pose before first goal
3. **Getting stuck?** Clear costmaps or set new goal
4. **Save often:** Maps can be lost if SLAM crashes

---

See [COMPLETE_NAVIGATION_GUIDE.md](COMPLETE_NAVIGATION_GUIDE.md) for detailed documentation!
