I'll give you a complete step-by-step guide to set up SLAM and Nav2 for your current Squarobot setup.

## Step-by-Step: Adding SLAM and Nav2 to Squarobot

### Step 1: Install Required Packages

```bash
sudo apt update
sudo apt install -y \
    ros-jazzy-slam-toolbox \
    ros-jazzy-navigation2 \
    ros-jazzy-nav2-bringup \
    ros-jazzy-robot-localization
```

### Step 2: Create SLAM Configuration File

```bash
cd ~/Final/src/squarobot_gazebo/config
nano slam_params.yaml
```

Paste this content:
```yaml
slam_toolbox:
  ros__parameters:
    solver_plugin: solver_plugins::CeresSolver
    ceres_linear_solver: SPARSE_NORMAL_CHOLESKY
    ceres_preconditioner: SCHUR_JACOBI
    ceres_trust_strategy: LEVENBERG_MARQUARDT
    ceres_dogleg_type: TRADITIONAL_DOGLEG
    ceres_loss_function: None

    odom_frame: odom
    map_frame: map
    base_frame: base_link
    scan_topic: /scan
    use_map_saver: true
    mode: mapping

    max_laser_range: 20.0
    minimum_time_interval: 0.5
    transform_publish_period: 0.02
    map_update_interval: 5.0
    
    stack_size_to_use: 40000000
    minimum_travel_distance: 0.2
    minimum_travel_heading: 0.2
    
    scan_buffer_size: 10
    scan_buffer_maximum_scan_distance: 20.0
    link_match_minimum_response_fine: 0.1  
    link_scan_maximum_distance: 1.5
    loop_search_maximum_distance: 3.0
    do_loop_closing: true 
    loop_match_minimum_chain_size: 10           
    loop_match_maximum_variance_coarse: 3.0  
    loop_match_minimum_response_coarse: 0.35    
    loop_match_minimum_response_fine: 0.45

    correlation_search_space_dimension: 0.5
    correlation_search_space_resolution: 0.01
    correlation_search_space_smear_deviation: 0.1 

    loop_search_space_dimension: 8.0
    loop_search_space_resolution: 0.05
    loop_search_space_smear_deviation: 0.03

    distance_variance_penalty: 0.5      
    angle_variance_penalty: 1.0    

    fine_search_angle_offset: 0.00349     
    coarse_search_angle_offset: 0.349   
    coarse_angle_resolution: 0.0349        
    minimum_angle_penalty: 0.9
    minimum_distance_penalty: 0.5
    use_response_expansion: true
```

Save with `Ctrl+O`, `Enter`, then `Ctrl+X`

### Step 3: Create Nav2 Configuration File

```bash
cd ~/Final/src/squarobot_gazebo/config
nano nav2_params.yaml
```

Paste this content (this is a minimal working version):
```yaml
bt_navigator:
  ros__parameters:
    use_sim_time: True
    global_frame: map
    robot_base_frame: base_link
    odom_topic: /odom
    bt_loop_duration: 10
    default_server_timeout: 20
    plugin_lib_names:
    - nav2_compute_path_to_pose_action_bt_node
    - nav2_follow_path_action_bt_node
    - nav2_spin_action_bt_node
    - nav2_wait_action_bt_node
    - nav2_back_up_action_bt_node
    - nav2_clear_costmap_service_bt_node
    - nav2_is_stuck_condition_bt_node
    - nav2_goal_reached_condition_bt_node
    - nav2_initial_pose_received_condition_bt_node
    - nav2_reinitialize_global_localization_service_bt_node
    - nav2_rate_controller_bt_node
    - nav2_recovery_node_bt_node
    - nav2_pipeline_sequence_bt_node
    - nav2_round_robin_node_bt_node
    - nav2_transform_available_condition_bt_node
    - nav2_goal_updater_node_bt_node
    - nav2_navigate_to_pose_action_bt_node

controller_server:
  ros__parameters:
    use_sim_time: True
    controller_frequency: 20.0
    min_x_velocity_threshold: 0.001
    min_y_velocity_threshold: 0.5
    min_theta_velocity_threshold: 0.001
    progress_checker_plugin: "progress_checker"
    goal_checker_plugins: ["goal_checker"]
    controller_plugins: ["FollowPath"]

    progress_checker:
      plugin: "nav2_controller::SimpleProgressChecker"
      required_movement_radius: 0.5
      movement_time_allowance: 10.0
    
    goal_checker:
      plugin: "nav2_controller::SimpleGoalChecker"
      xy_goal_tolerance: 0.2
      yaw_goal_tolerance: 0.3
      stateful: True
    
    FollowPath:
      plugin: "dwb_core::DWBLocalPlanner"
      min_vel_x: 0.0
      min_vel_y: 0.0
      max_vel_x: 0.3
      max_vel_y: 0.0
      max_vel_theta: 1.0
      min_speed_xy: 0.0
      max_speed_xy: 0.3
      min_speed_theta: 0.0
      acc_lim_x: 2.5
      acc_lim_y: 0.0
      acc_lim_theta: 3.2
      decel_lim_x: -2.5
      decel_lim_y: 0.0
      decel_lim_theta: -3.2
      vx_samples: 20
      vy_samples: 0
      vtheta_samples: 40
      sim_time: 1.5
      linear_granularity: 0.05
      angular_granularity: 0.025
      transform_tolerance: 0.2
      short_circuit_trajectory_evaluation: True
      stateful: True
      critics: ["RotateToGoal", "Oscillation", "BaseObstacle", "GoalAlign", "PathAlign", "PathDist", "GoalDist"]
      BaseObstacle.scale: 0.02
      PathAlign.scale: 32.0
      GoalAlign.scale: 24.0
      PathDist.scale: 32.0
      GoalDist.scale: 24.0
      RotateToGoal.scale: 32.0

local_costmap:
  local_costmap:
    ros__parameters:
      update_frequency: 5.0
      publish_frequency: 2.0
      global_frame: odom
      robot_base_frame: base_link
      use_sim_time: True
      rolling_window: true
      width: 3
      height: 3
      resolution: 0.05
      robot_radius: 0.15
      plugins: ["obstacle_layer", "inflation_layer"]
      obstacle_layer:
        plugin: "nav2_costmap_2d::ObstacleLayer"
        enabled: True
        observation_sources: scan
        scan:
          topic: /scan
          max_obstacle_height: 2.0
          clearing: True
          marking: True
          data_type: "LaserScan"
          raytrace_max_range: 3.0
          raytrace_min_range: 0.0
          obstacle_max_range: 2.5
          obstacle_min_range: 0.0
      inflation_layer:
        plugin: "nav2_costmap_2d::InflationLayer"
        cost_scaling_factor: 3.0
        inflation_radius: 0.55
      always_send_full_costmap: True

global_costmap:
  global_costmap:
    ros__parameters:
      update_frequency: 1.0
      publish_frequency: 1.0
      global_frame: map
      robot_base_frame: base_link
      use_sim_time: True
      robot_radius: 0.15
      resolution: 0.05
      track_unknown_space: true
      plugins: ["static_layer", "obstacle_layer", "inflation_layer"]
      obstacle_layer:
        plugin: "nav2_costmap_2d::ObstacleLayer"
        enabled: True
        observation_sources: scan
        scan:
          topic: /scan
          max_obstacle_height: 2.0
          clearing: True
          marking: True
          data_type: "LaserScan"
          raytrace_max_range: 3.0
          raytrace_min_range: 0.0
          obstacle_max_range: 2.5
          obstacle_min_range: 0.0
      static_layer:
        plugin: "nav2_costmap_2d::StaticLayer"
        map_subscribe_transient_local: True
      inflation_layer:
        plugin: "nav2_costmap_2d::InflationLayer"
        cost_scaling_factor: 3.0
        inflation_radius: 0.55
      always_send_full_costmap: True

planner_server:
  ros__parameters:
    expected_planner_frequency: 20.0
    use_sim_time: True
    planner_plugins: ["GridBased"]
    GridBased:
      plugin: "nav2_navfn_planner/NavfnPlanner"
      tolerance: 0.5
      use_astar: false
      allow_unknown: true

behavior_server:
  ros__parameters:
    costmap_topic: local_costmap/costmap_raw
    footprint_topic: local_costmap/published_footprint
    cycle_frequency: 10.0
    behavior_plugins: ["spin", "backup", "wait"]
    spin:
      plugin: "nav2_behaviors::Spin"
    backup:
      plugin: "nav2_behaviors::BackUp"
    wait:
      plugin: "nav2_behaviors::Wait"
    global_frame: odom
    robot_base_frame: base_link
    transform_tolerance: 0.1
    use_sim_time: true
    simulate_ahead_time: 2.0
    max_rotational_vel: 1.0
    min_rotational_vel: 0.4
    rotational_acc_lim: 3.2
```

Save and exit.

### Step 4: Create SLAM Launch File

```bash
cd ~/Final/src/squarobot_gazebo/launch
nano slam.launch.py
```

Paste this:
```python
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    pkg_squarobot_gazebo = get_package_share_directory('squarobot_gazebo')
    slam_params_file = os.path.join(pkg_squarobot_gazebo, 'config', 'slam_params.yaml')

    return LaunchDescription([
        Node(
            package='slam_toolbox',
            executable='async_slam_toolbox_node',
            name='slam_toolbox',
            output='screen',
            parameters=[slam_params_file, {'use_sim_time': True}]
        )
    ])
```

Save and exit.

### Step 5: Create Navigation Launch File

```bash
cd ~/Final/src/squarobot_gazebo/launch
nano navigation.launch.py
```

Paste this:
```python
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():
    pkg_squarobot_gazebo = get_package_share_directory('squarobot_gazebo')
    nav2_params_file = os.path.join(pkg_squarobot_gazebo, 'config', 'nav2_params.yaml')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')

    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(nav2_bringup_dir, 'launch', 'navigation_launch.py')
            ),
            launch_arguments={
                'params_file': nav2_params_file,
                'use_sim_time': 'True'
            }.items()
        )
    ])
```

Save and exit.

### Step 6: Rebuild Package

```bash
cd ~/Final
colcon build --packages-select squarobot_gazebo --symlink-install
source install/setup.bash
```

### Step 7: Test SLAM (Mapping)

**Terminal 1 - Launch Simulation:**
```bash
cd ~/Final
source install/setup.bash
ros2 launch squarobot_gazebo simulation_with_rviz.launch.py
```

**Terminal 2 - Launch SLAM:**
```bash
cd ~/Final
source install/setup.bash
ros2 launch squarobot_gazebo slam.launch.py
```

**Terminal 3 - Teleoperate:**
```bash
cd ~/Final
source install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

### Step 8: Configure RViz for SLAM

In RViz window:
1. Change **Fixed Frame** from `base_link` to `map`
2. Click **Add** button
3. Select **By topic** → `/map` → **Map** → **OK**
4. You should now see the map building in real-time!

### Step 9: Drive Around and Build Map

Use teleop keys:
- `i` = forward
- `k` = stop  
- `j` = turn left
- `l` = turn right
- `,` = backward

Drive through the entire wall maze until you see a complete map in RViz.

### Step 10: Save Your Map

```bash
cd ~/Final
ros2 run nav2_map_server map_saver_cli -f my_maze_map
```

This creates two files:
- `my_maze_map.yaml` (metadata)
- `my_maze_map.pgm` (image)

### Step 11: Test Navigation (After Mapping)

**Stop SLAM** (Ctrl+C in Terminal 2), then:

**Terminal 2 - Launch Navigation:**
```bash
cd ~/Final
source install/setup.bash
ros2 launch squarobot_gazebo navigation.launch.py
```

**Terminal 4 - Load Your Map:**
```bash
cd ~/Final
source install/setup.bash
ros2 run nav2_map_server map_server --ros-args -p yaml_filename:=$PWD/my_maze_map.yaml -p use_sim_time:=true
```

**Terminal 5 - Start Lifecycle Manager:**
```bash
ros2 run nav2_lifecycle_manager lifecycle_manager --ros-args -p use_sim_time:=true -p autostart:=true -p node_names:="['map_server']"
```

### Step 12: Set Initial Pose and Navigate

In RViz:
1. Click **"2D Pose Estimate"** button (top toolbar)
2. Click on map where robot is located
3. Drag to set orientation
4. Click **"2D Goal Pose"** button
5. Click where you want robot to go
6. Watch it navigate autonomously!

---

## Quick Reference Commands

**Full SLAM Session:**
```bash
# Terminal 1
ros2 launch squarobot_gazebo simulation_with_rviz.launch.py

# Terminal 2
ros2 launch squarobot_gazebo slam.launch.py

# Terminal 3
ros2 run teleop_twist_keyboard teleop_twist_keyboard

# When done mapping:
ros2 run nav2_map_server map_saver_cli -f my_map
```

**Full Navigation Session:**
```bash
# Terminal 1
ros2 launch squarobot_gazebo simulation_with_rviz.launch.py

# Terminal 2  
ros2 launch squarobot_gazebo navigation.launch.py

# Terminal 3
ros2 run nav2_map_server map_server --ros-args -p yaml_filename:=/path/to/my_map.yaml -p use_sim_time:=true
```

That's it! You now have SLAM and Nav2 working with your Squarobot! 🎉

Similar code found with 1 license type



natraj@natraj-IdeaPad-Gaming-3-15ACH6:~/Final$ ros2 lifecycle set /slam_toolbox configure
ros2 lifecycle set /slam_toolbox activate
Transitioning successful
Transitioning successful
natraj@natraj-IdeaPad-Gaming-3-15ACH6:~/Final$ ^C
natraj@natraj-IdeaPad-Gaming-3-15ACH6:~/Final$ ros2 lifecycle set /slam_toolbox configure
Transitioning successful
natraj@natraj-IdeaPad-Gaming-3-15ACH6:~/Final$ ros2 lifecycle set /slam_toolbox activate
Transitioning successful
natraj@natraj-IdeaPad-Gaming-3-15ACH6:~/Final$ 