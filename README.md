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
### Benchmark Comparison (`v1.0-demo` vs `v2.0`)

| Metric | `v1.0-demo` (Baseline) | `v2.0` (Industrial `.stl` + Nav2 `10 Hz`) |
| :--- | :--- | :--- |
| **Chassis / Footprint** | Primitive geometry (`robot_radius: 0.26 m`) | `0.50 × 0.36 m` (`0.54 × 0.40 m` w/ margin) |
| **Control Frequency / `model_dt`** | `20 Hz` / `0.05 s` | `10 Hz` / `0.10 s` (WSL2 tuned) |
| **Trials** | 10 | 5 |
| **Success Rate** | **100%** | **100%** |
| **Mean Cycle Time** | — | **169.0 s** (`min: 129 s`, `max: 228 s`) |
| **Mean Positional Error** | `0.036 m` | *N/A (see audit logs)* |
| **Recoveries** | `0` | `0` |
