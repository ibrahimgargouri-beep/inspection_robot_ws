# README — Day 12: Unified System Bringup & RGB-D Depth Inspection

**Project:** Autonomous 3D Industrial Inspection Robot (ROS 2 Jazzy, Gazebo Harmonic, Nav2)

**Target Directory:** `~/inspection_ws/docs/`

**Milestone Tag:** `v0.8-bringup`

## 1. Objectives & Achieved Deliverables

- **Unified Bringup Package (`inspection_robot_bringup`):** Created a master ROS 2 launch file (`full_system.launch.py`) orchestrating Gazebo Harmonic, `robot_state_publisher`, `ros_gz_bridge`, Nav2, RViz2, RGB-D vision, and the autonomous mission manager in a single command.
- **RGB-D Depth Fusion (`station_detector.py`):** Upgraded the OpenCV HSV detector to subscribe to `/camera/depth/image_raw`, compute median distance in meters over a $11 \times 11$ pixel ROI at the center of each detected station, and publish `/vision/station_distance` (`std_msgs/msg/Float32`).
- **Persistent RViz2 Visualization:** Configured and saved `/vision/annotated_image` directly inside `nav.rviz` so the live camera feed and distance overlays open automatically on startup.

## 2. Staged Startup Sequence (`full_system.launch.py`)

| Delay ($t$) | Component Launched | Package | Description |
|---|---|---|---|
| $0.0\text{ s}$ | `sim.launch.py` | `inspection_robot_gazebo` | Starts Gazebo Harmonic world, spawns robot, launches `ros_gz_bridge` |
| $5.0\text{ s}$ | `navigation.launch.py` | `inspection_robot_navigation` | Starts `map_server`, AMCL localization, and Nav2 lifecycle nodes |
| $7.0\text{ s}$ | `rviz2` (`nav.rviz`) | `inspection_robot_description` | Opens RViz2 with costmaps, TF, and `/vision/annotated_image` panel |
| $9.0\text{ s}$ | `station_detector` | `inspection_robot_vision` | Starts HSV + RGB-D depth estimation node |
| $12.0\text{ s}$ | `mission_manager` | `inspection_robot_mission` | Executes the autonomous `Station A -> Station B -> Station C -> Origin` loop |

## 3. Single-Command Execution

```bash
cd ~/inspection_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch inspection_robot_bringup full_system.launch.py
```

Optional runtime flags:
- `use_rviz:=false` — Disable RViz2 GUI.
- `run_mission:=false` — Launch simulation, Nav2, and RGB-D vision without starting the mission loop.

## 4. Visual Verification

- **Station B (Green) RGB-D Detection:** `docs/rgbd_station_b_distance.png`
- **Station C (Blue) RGB-D Detection (`0.60 m`):** `docs/rgbd_station_c_distance.png`