# Autonomous Inspection Robot (ROS 2 Jazzy + Gazebo Harmonic + Nav2 + OpenCV)

An end-to-end autonomous mobile inspection robot simulated in **Gazebo Harmonic** and powered by **ROS 2 Jazzy**, **Nav2**, and **OpenCV (RGB-D)**. The robot maps an indoor facility using LiDAR SLAM, localizes with AMCL, navigates autonomously between inspection checkpoints (`Station A -> Station B -> Station C -> Origin`), identifies color-coded targets with real-time depth distance estimation, and generates structured inspection reports.

---

## Key Features

- **Unified One-Command Bringup (`inspection_robot_bringup`):** Launches Gazebo Harmonic, `robot_state_publisher`, `ros_gz_bridge`, Nav2, RViz2, RGB-D vision, and the autonomous mission orchestrator via `full_system.launch.py`.
- **Tuned Nav2 Navigation (`inspection_robot_navigation`):** MPPI controller, NavFn (Dijkstra), and AMCL localization validated across a 10-trial benchmark (**100% success rate**, **0.091 m (9.07 cm) mean goal error**).
- **RGB-D Visual Station Inspection (`inspection_robot_vision`):** OpenCV HSV segmentation combined with `/camera/depth/image_raw` median ROI depth estimation, publishing `/vision/detected_station`, `/vision/station_distance`, and `/vision/annotated_image`.
- **Autonomous Mission Orchestration (`inspection_robot_mission`):** Action-client state machine executing the full multi-station inspection loop and exporting automated CSV and Markdown audit logs.

---

## Repository Architecture

```text
inspection_ws/
├── src/
│   ├── inspection_robot_description/   # URDF/Xacro robot model, sensors, RViz configs
│   ├── inspection_robot_gazebo/        # Industrial world, colored stations, ros_gz_bridge
│   ├── inspection_robot_navigation/    # AMCL, Nav2 parameters, multi-trial benchmark scripts
│   ├── inspection_robot_vision/        # OpenCV HSV + RGB-D station detector node
│   ├── inspection_robot_mission/       # Autonomous 3-station mission manager & report generator
│   └── inspection_robot_bringup/       # Master launch file (full_system.launch.py)
├── docs/                               # Technical guides (Days 1–12), reports, and screenshots
└── results/                            # Benchmark CSV metrics & mission inspection reports
```

---

## Quick Start

### 1. Build the Workspace
```bash
cd ~/inspection_ws
colcon build --symlink-install
source install/setup.bash
```

### 2. Run the Full Autonomous Inspection System (Single Command)
```bash
ros2 launch inspection_robot_bringup full_system.launch.py
```

Optional launch arguments:
- `use_rviz:=false` — Run headless without opening RViz2.
- `run_mission:=false` — Start simulation, Nav2, and RGB-D vision without auto-starting the mission loop.

---

## Validation & Benchmark Summary

| Subsystem | Metric | Result |
|---|---|---|
| **Nav2 Multi-Trial Benchmark** | Success Rate (10 trials) | **100% (10/10)** |
| **Nav2 Positional Accuracy** | Mean Euclidean Error | **0.091 m (9.07 cm)** |
| **RGB-D Station Detection** | Station A / B / C Classification | **3/3 PASS (with live depth in meters)** |
| **End-to-End Mission Loop** | Full `A -> B -> C -> Origin` Audit | **PASS (`docs/mission_day11_report.md`)** |

---

## Visual Results

- **Station B (Green) RGB-D Detection:** `docs/rgbd_station_b_distance.png`
- **Station C (Blue) RGB-D Detection (`0.60 m`):** `docs/rgbd_station_c_distance.png`

---

## Technical Documentation Index

- **[Days 1–2: Workspace Setup & URDF Robot Modeling](docs/README_days_1_2.md)**
- **[Days 3–4: Gazebo Harmonic World & Sensor Bridge](docs/README_days_3_4.md)**
- **[Days 5–7: LiDAR SLAM Mapping & Nav2 Navigation Setup](docs/README_days_5_6_7.md)**
- **[Days 8–9: Nav2 Tuning & 10-Trial Benchmark](docs/README_days_8_9.md)**
- **[Days 10–11: OpenCV Vision & Autonomous Inspection Mission](docs/README_days_10_11.md)**
- **[Day 12: Unified Bringup & RGB-D Depth Inspection](docs/README_day_12.md)**
- **[Day 11 Automated Mission Report](docs/mission_day11_report.md)**
### Benchmark & Technical Comparison (`v1.0-demo` vs `v2.0`)

| Category | Metric | `v1.0-demo` (Baseline) | `v2.0` (Industrial Upgrade) | Change / Impact |
| :--- | :--- | :--- | :--- | :--- |
| **Mechanics** | Chassis Geometry | Primitive shapes | Industrial **`.stl` meshes** (`0.50 × 0.36 m`) | Realistic mass, inertia & wheel friction in Gazebo |
| **Nav2 Costmap** | Footprint Model | Circular (`robot_radius: 0.26 m`) | Rectangular **`0.54 × 0.40 m`** (`+2 cm` margin) | Tighter, safer clearance matching real chassis |
| **Nav2 Safety** | `collision_monitor` (`time_before_collision`) | `1.2 s` | **`0.5 s`** | Eliminated premature stops near inspection stations |
| **Control Loop** | Controller / Planner Frequency | `20.0 Hz` | **`10.0 Hz`** | Stabilized CPU load & eliminated drops under WSL2 |
| **MPPI Controller** | `model_dt` | `0.05 s` | **`0.10 s`** (`1 / 10 Hz`) | Fixed `controller_server` lifecycle crash on startup |
| **Benchmark** | Automated Trials | `10` cycles | `5` cycles (`benchmark_v2.csv`) | Scripted end-to-end patrol validation |
| **Reliability** | **Success Rate** | **100%** (10/10) | **100%** (5/5) | Zero regressions after major mechanical/Nav2 overhaul |
| **Reliability** | **Nav2 Recoveries** | `0` | **`0`** | Smooth, deadlock-free autonomous navigation |
| **Performance** | **Mean Cycle Time** | *Not logged in v1* | **`169.0 s`** (`min: 129 s`, `max: 228 s`) | New baseline established for `v3.0` RL/PPO comparison |
| **Accuracy** | **Mean Positional Error** | `0.036 m` | *Pending audit export* | Same AMCL & goal tolerance configuration retained |
