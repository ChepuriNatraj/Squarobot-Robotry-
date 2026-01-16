# Archive Folder

This folder contains archived files that are no longer actively used in the project but are kept for reference.

## Contents

### backup_launch_files/
Old/backup launch files from early development. These have been superseded by the current launch files in:
- `src/squarobot_gazebo/launch/` - Production launch files
- `src/squarobot_urdf/launch/` - Development/visualization launch files

**Files:**
- `navigation.launch.py` - Old navigation launcher
- `simulation.launch.py` - Old simulation launcher
- `simulation_with_rviz.launch.py` - Old simulation with RViz
- `slam_nav_simulation.launch.py` - Old SLAM navigation
- `slam_simulation.launch.py` - Old SLAM mapping

**Status:** Archived on January 17, 2026

**Reason:** Replaced by improved launch files in squarobot_gazebo package with better:
- Gazebo Harmonic integration
- AMCL localization
- Nav2 stack configuration
- Error handling
- Documentation

## Usage

These files are kept for historical reference only. For current functionality, use launch files from the `src/squarobot_gazebo/launch/` directory.

See [docs/LAUNCH_FILES_REFERENCE.md](../docs/LAUNCH_FILES_REFERENCE.md) for complete documentation of current launch files.
