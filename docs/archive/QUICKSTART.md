# Quick Start Guide - Squarobot Gazebo Simulation

## What You Have Now

A complete, self-contained simulation package in `squarobot_gazebo` that:
- ✅ Uses the `simple_wall.sdf` world with maze walls
- ✅ Contains all robot files (URDF, meshes, Gazebo properties)
- ✅ Launches with Gazebo Harmonic
- ✅ Publishes lidar data, odometry, and joint states
- ✅ Accepts velocity commands for robot control
- ✅ Fully compatible with ROS 2 Jazzy

## Launch the Simulation

### Option 1: With RViz (Recommended) 🌟

```bash
# Terminal 1: Launch simulation + RViz together
cd ~/Final
source install/setup.bash
ros2 launch squarobot_gazebo simulation_with_rviz.launch.py
```

This single command opens:
- ✅ Gazebo with robot in wall maze
- ✅ RViz2 with pre-configured displays:
  - Fixed Frame: `odom`
  - LaserScan: `/scan` (red, Best Effort)
  - RobotModel: 3D robot visualization
  - TF: All coordinate frames
  - Grid: For reference

### Option 2: Simulation Only

```bash
# Terminal 1: Launch simulation only
cd ~/Final
source install/setup.bash
ros2 launch squarobot_gazebo simulation.launch.py
```

You should see:
- Gazebo window with robot in the wall maze
- **RViz2 window with robot model and lidar scan visible** (if using simulation_with_rviz.launch.py)
- No critical errors (some EGL warnings are harmless)
- Bridge creating connections for `/scan`, `/cmd_vel`, `/odom`, `/joint_states`

## Control the Robot

```bash
# Terminal 2: Keyboard teleoperation
source ~/Final/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

**Controls**:
- `i` = forward
- `k` = stop
- `,` = backward
- `j` = turn left
- `l` = turn right
- `q/z` = increase/decrease speed

## Visualize in RViz

**If you used `simulation_with_rviz.launch.py`, RViz is already running!** ✅

**If you used `simulation.launch.py`, start RViz manually:**

```bash
# Terminal 3: RViz visualization
source ~/Final/install/setup.bash
ros2 run rviz2 rviz2 -d ~/Final/install/squarobot_gazebo/share/squarobot_gazebo/config/sim.rviz
```

**Or load the config manually in RViz:**
1. Open RViz: `ros2 run rviz2 rviz2`
2. File → Open Config → Navigate to `config/sim.rviz`

**Setup in RViz**:
1. **Fixed Frame**: Change from `map` to `odom` (already set in sim.rviz)
2. **Add LaserScan**:
   - Click "Add" → "By topic" → `/scan` (already configured in sim.rviz)
   - Set "Reliability Policy" to "Best Effort"
3. **Add RobotModel**:
   - Click "Add" → "RobotModel" (already configured in sim.rviz)
4. **Add TF**:
   - Click "Add" → "TF" to see all frames (already configured in sim.rviz)

**Note**: If you launched with `simulation_with_rviz.launch.py`, all displays are pre-configured!

## Verify Everything Works

```bash
# Check published topics
ros2 topic list

# Should see:
# /scan
# /cmd_vel
# /odom
# /joint_states
# /tf
# /tf_static

# Echo lidar data
ros2 topic echo /scan --once

# Echo odometry
ros2 topic echo /odom --once

# Check TF frames
ros2 run tf2_ros tf2_echo odom base_link
```

## Package Structure

```
squarobot_gazebo/
├── launch/
│   └── simulation.launch.py   ← Main launch file
├── worlds/
│   └── simple_wall.sdf        ← Your wall maze world
├── gazebo/
│   ├── squaroboturdf.xacro    ← Robot description
│   └── squaroboturdf.gazebo   ← Sensors & physics
├── meshes/                     ← 3D models
└── SIMULATION_SETUP.md         ← Full documentation
```

## What's Different from squarobot_urdf?

| Feature | squarobot_urdf | squarobot_gazebo |
|---------|----------------|------------------|
| World | Empty world | Wall maze (simple_wall.sdf) |
| Files | Separated packages | All in one package |
| Launch | gz_sim.launch.py | simulation.launch.py |

## Quick Test Script

```bash
# One-line test to launch everything with visualization
cd ~/Final && source install/setup.bash && \
ros2 launch squarobot_gazebo simulation_with_rviz.launch.py &
sleep 8 && \
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}}" --once
```

This should:
1. Launch Gazebo + RViz2
2. Wait 8 seconds for everything to initialize
3. Send a forward command
4. Robot should move forward (visible in both Gazebo and RViz)

## Troubleshooting

**Problem**: "Unable to find file" error
```bash
# Solution: Rebuild package
cd ~/Final
colcon build --packages-select squarobot_gazebo --symlink-install
source install/setup.bash
```

**Problem**: Lidar not visible in RViz
```bash
# Solution: Check these
ros2 topic hz /scan              # Should show ~10 Hz
ros2 topic echo /scan --once     # Should show laser data
# In RViz: Set Fixed Frame to "odom" and Reliability to "Best Effort"
```

**Problem**: Robot not moving
```bash
# Solution: Test manually
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.3}}" -r 10
# Robot should move forward in Gazebo
```

## Next Steps

1. **SLAM**: Use this with `slam_toolbox` for mapping
   ```bash
   ros2 launch slam_toolbox online_async_launch.py
   ```

2. **Navigation**: Use with Nav2 for autonomous navigation

3. **Custom Worlds**: Edit `worlds/simple_wall.sdf` or create new worlds

4. **Modify Robot**: Edit `gazebo/squaroboturdf.xacro` to add sensors

## Need Help?

- Full documentation: [SIMULATION_SETUP.md](./SIMULATION_SETUP.md)
- Check logs: `~/.ros/log/latest/`
- Test topics: `ros2 topic list` and `ros2 topic hz <topic_name>`
- Verify TF: `ros2 run tf2_tools view_frames`

## Summary

You now have a **complete, working simulation** that:
- Runs in Gazebo Harmonic with the wall maze
- Has full sensor integration (lidar, odometry)
- Accepts velocity commands
- Is ready for SLAM and navigation
- Is self-contained in one package

**To launch**: `ros2 launch squarobot_gazebo simulation_with_rviz.launch.py` 🚀
