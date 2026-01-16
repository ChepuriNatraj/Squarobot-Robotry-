# LaserScan Invisible in RViz - Issue Resolution

**Date:** January 15, 2026  
**Issue:** Lidar sensor data not visible in RViz despite being published  
**Status:** ✅ RESOLVED

---

## Problem Description

After successfully migrating the Squarobot from Gazebo Classic to Gazebo Harmonic, the lidar sensor was functioning in Gazebo but **not visible in RViz**. 

### Symptoms:
- `/scan` topic was being published by Gazebo
- RViz showed continuous error messages:
  ```
  [rviz2]: Message Filter dropping message: frame 'squarobot/base_link/lidar' 
  at time X.XXX for reason 'discarding message because the queue is full'
  ```
- LaserScan display in RViz showed no red laser points
- No transform available for the lidar frame

---

## Root Cause Analysis

### Investigation Steps:

1. **Verified RViz Configuration:**
   - LaserScan display had correct topic: `/scan`
   - Reliability Policy was set to "Best Effort" ✓
   - Fixed Frame was `odom` ✓

2. **Checked Topic Publishing:**
   ```bash
   ros2 topic list  # /scan was present
   ros2 topic echo /scan  # Data was being published
   ```

3. **Examined Error Messages:**
   The key clue was in the frame name: `squarobot/base_link/lidar`

4. **Identified Frame Mismatch:**
   - **Expected frame_id:** `lidar_1` (as defined in URDF)
   - **Actual frame_id in messages:** `squarobot/base_link/lidar`

### The Core Issue:

**Gazebo Harmonic automatically prefixes sensor frame IDs with the complete model hierarchy:**
- Model name: `squarobot`
- Parent link: `base_link`  
- Sensor link: `lidar`
- **Result:** `squarobot/base_link/lidar`

This differs from Gazebo Classic, which respected the `<frame_id>` tag in sensor definitions.

RViz was looking for transforms to `lidar_1` but Gazebo was publishing with `squarobot/base_link/lidar`, creating a **transform lookup failure**.

---

## Solution

### Fix #1: Remove Invalid `<frame_id>` Tag

**File:** `src/squarobot_urdf/urdf/squaroboturdf.gazebo`

**Problem:** The `<frame_id>` tag inside `<sensor>` is not valid in Gazebo Harmonic SDF format.

**Action:** Removed the `<frame_id>lidar_1</frame_id>` line from the sensor definition.

**Before:**
```xml
<gazebo reference="lidar_1">
  <sensor name="lidar" type="gpu_lidar">
    <always_on>true</always_on>
    <visualize>true</visualize>
    <topic>/scan</topic>
    <frame_id>lidar_1</frame_id>  <!-- INVALID IN HARMONIC -->
    <update_rate>10</update_rate>
    ...
  </sensor>
</gazebo>
```

**After:**
```xml
<gazebo reference="lidar_1">
  <sensor name="lidar" type="gpu_lidar">
    <always_on>true</always_on>
    <visualize>true</visualize>
    <topic>/scan</topic>
    <update_rate>10</update_rate>
    ...
  </sensor>
</gazebo>
```

**Result:** Eliminated Gazebo warnings about undefined XML elements.

---

### Fix #2: Add Static Transform Publisher

**File:** `src/squarobot_urdf/launch/gz_sim.launch.py`

**Problem:** RViz needs a transform from `odom` → `base_link` → `lidar_1`, but Gazebo publishes data with frame `squarobot/base_link/lidar`.

**Solution:** Create a static identity transform to bridge the two frame names.

**Code Added:**
```python
# Static transform to fix lidar frame_id
# Gazebo publishes with frame 'squarobot/base_link/lidar', RViz expects 'lidar_1'
static_tf_lidar = Node(
    package='tf2_ros',
    executable='static_transform_publisher',
    arguments=['0', '0', '0', '0', '0', '0', 'lidar_1', 'squarobot/base_link/lidar'],
    output='screen'
)
```

**Updated LaunchDescription:**
```python
return LaunchDescription([
    set_gz_resource_path,
    robot_state_publisher,
    gz_sim,
    create_entity,
    bridge,
    static_tf_lidar,  # <-- ADDED
])
```

**What This Does:**
- Creates an identity transform (zero translation, zero rotation)
- Connects `lidar_1` frame to `squarobot/base_link/lidar` frame
- Allows RViz to find the transform chain: `odom` → `base_link` → `lidar_1` → `squarobot/base_link/lidar`

---

## Build and Test

### Clean Rebuild:
```bash
cd /home/natraj/Final
rm -rf build/ install/
colcon build --symlink-install
source install/setup.bash
```

### Launch Simulation:
```bash
ros2 launch squarobot_urdf simulation.launch.py
```

### Verification:
1. **Check TF Tree:**
   ```bash
   ros2 run tf2_tools view_frames
   ```
   Should show: `odom` → `base_link` → `lidar_1` → `squarobot/base_link/lidar`

2. **Verify /scan Topic:**
   ```bash
   ros2 topic echo /scan --once
   ```
   Should show LaserScan messages with frame_id: `squarobot/base_link/lidar`

3. **Visual Confirmation:**
   - Open RViz (included in simulation launch)
   - LaserScan display shows red laser points ✓
   - No more frame dropping errors ✓

---

## Key Takeaways

### Gazebo Classic vs Gazebo Harmonic Differences:

| Aspect | Gazebo Classic | Gazebo Harmonic |
|--------|----------------|-----------------|
| Frame ID Tag | `<frame_id>` tag respected | `<frame_id>` tag ignored (invalid) |
| Sensor Frame Naming | Uses custom frame_id | Auto-generates: `model/parent_link/sensor_link` |
| Frame Hierarchy | Flat structure possible | Always hierarchical |

### Best Practices:

1. **Don't use `<frame_id>` in Gazebo Harmonic sensor definitions** - it's not supported
2. **Use static transforms** to bridge frame name mismatches
3. **Always check frame_id** in published messages during debugging
4. **Clean rebuild** after URDF/Gazebo config changes to clear cached conversions

---

## Files Modified

| File | Change | Purpose |
|------|--------|---------|
| `urdf/squaroboturdf.gazebo` | Removed `<frame_id>` tag | Eliminate invalid SDF warnings |
| `launch/gz_sim.launch.py` | Added static_transform_publisher node | Bridge frame name mismatch |
| `config/sim.rviz` | Fixed Frame set to `odom` | Proper transform root |

---

## Related Issues Resolved

1. ✅ Frame_id XML warnings eliminated
2. ✅ LaserScan visible in RViz
3. ✅ Transform chain complete
4. ✅ No message dropping errors

---

## Future Improvements (Optional)

1. Update static_transform_publisher to use new-style arguments to eliminate deprecation warning:
   ```python
   arguments=['--x', '0', '--y', '0', '--z', '0', 
              '--roll', '0', '--pitch', '0', '--yaw', '0',
              '--frame-id', 'lidar_1', '--child-frame-id', 'squarobot/base_link/lidar']
   ```

2. Consider renaming the URDF link to match Gazebo's expected naming if creating a new robot

---

**Issue Resolution Complete!** The lidar sensor is now fully functional and visible in both Gazebo and RViz.
