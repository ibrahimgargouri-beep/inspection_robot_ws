# Day 13 — Industrial Upgrade (`v2.0`) & Merged Roadmap (`v2.0` + `v3.0` RL/PPO)

**Project:** Autonomous Mobile Inspection Robot (`inspection_robot_ws`)  
**Stack:** ROS 2 Jazzy · Gazebo Harmonic · Nav2 (`MPPI` + `SmacPlanner2D`) · OpenCV (RGB-D) · Gymnasium · Stable-Baselines3 (PPO)  
**Environment:** Ubuntu 24.04 (WSL2)  
**Author:** Ibrahim Gargouri  

---

## 1. Status Overview

| Version | Day | Status | Summary |
| :--- | :--- | :--- | :--- |
| **`v1.0-demo`** | Day 1–12 | Released (Tagged) | Functional prototype with primitive geometry, LiDAR SLAM, AMCL, Nav2 (`MPPI`), RGB-D OpenCV detection, and automated `Station A → B → C → Origin` patrol loop (`100%` success, `0.036 m` error, `0` recoveries). |
| **`v2.0`** | **Day 13** | **Completed & Benchmarked** | Industrial `0.50 × 0.36 m` `.stl` chassis, realistic inertia/friction, Nav2 rectangular `footprint` (`0.54 × 0.40 m`), `collision_monitor` tuning (`0.5 s`), `10 Hz` / `model_dt: 0.1 s` stabilization, and 5-trial benchmark (`100%` success, `169.0 s` mean cycle time, `0` recoveries). |
| **`v3.0`** *(merged into v2 roadmap)* | Day 14+ | Next Phase | Fast 2D **Gymnasium** training environment + **PPO** (`Stable-Baselines3`) policy deployed inside **Gazebo Harmonic** via a ROS 2 node (`ppo_controller_node.py`), benchmarked head-to-head against Nav2 (`MPPI`). |

---

## 2. Day 13 Completed Work (`v2.0`)

### 2.1 Industrial Mechanical Design & Gazebo Harmonic Physics
* Replaced the primitive `v1.0` chassis with an industrial-grade **`0.50 × 0.36 m`** frame using custom **`.stl` meshes**.
* Updated inertial matrices and wheel friction parameters in **Gazebo Harmonic** for realistic differential-drive dynamics.
* Validated basic kinematic response via direct `/cmd_vel` commands.

### 2.2 Nav2 Adaptation & WSL2 Stabilization (`nav2_params.yaml`)
File updated: `src/inspection_robot_navigation/config/nav2_params.yaml`

* **Rectangular Footprint (`local_costmap` & `global_costmap`):**
  * Replaced `robot_radius: 0.26` with the exact rectangular footprint including a `2 cm` safety margin on each side (`0.54 × 0.40 m`):
    ```yaml
    footprint: "[ [0.27, 0.20], [0.27, -0.20], [-0.27, -0.20], [-0.27, 0.20] ]"
    ```
* **Collision Monitor Calibration:**
  * Reduced `time_before_collision` from `1.2 s` to **`0.5 s`** to eliminate premature stops when approaching target stations (`A`, `B`, `C`).
* **Control & Planner Frequency Stabilization (WSL2):**
  * Lowered `controller_frequency` and `expected_planner_frequency` from `20.0 Hz` to **`10.0 Hz`**.
* **MPPI `model_dt` Alignment (Root Cause Fix):**
  * Resolved the `controller_server` lifecycle crash:
    `Original error: Controller period more then model dt, set it equal to model dt`
  * Updated `model_dt` from `0.05 s` to **`0.1 s`** (`1 / 10 Hz`), allowing the entire Nav2 stack to transition cleanly to **`active`** in RViz2.

### 2.3 Automated `v2.0` Benchmark Validation (`benchmark_v2.csv`)
Executed **5 consecutive autonomous patrol cycles** (`Station A → Station B → Station C → Origin`) using `ros2 run inspection_robot_mission mission_manager`.

| Trial | Status | Duration (s) |
| :---: | :---: | :---: |
| 1 | `SUCCESS` | `228` |
| 2 | `SUCCESS` | `133` |
| 3 | `SUCCESS` | `176` |
| 4 | `SUCCESS` | `129` |
| 5 | `SUCCESS` | `179` |

* **Success Rate:** **100%** (5/5)
* **Mean Cycle Time:** **169.0 s** (`min: 129 s`, `max: 228 s`)
* **Recoveries:** **0**

### 2.4 Benchmark & Technical Comparison (`v1.0-demo` vs `v2.0`)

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

---

## 3. Detailed Merged Roadmap (`v2.0` + `v3.0` RL/PPO)

### Phase 1 — Industrial Hardware & Nav2 Baseline (`v2.0` — Completed on Day 13)
- [x] Upgrade robot chassis to `0.50 × 0.36 m` with industrial `.stl` meshes.
- [x] Tune inertial properties and wheel friction in Gazebo Harmonic.
- [x] Configure rectangular `footprint` (`0.54 × 0.40 m`) in both Nav2 costmaps.
- [x] Tune `collision_monitor` (`time_before_collision: 0.5 s`).
- [x] Stabilize control/planner loops at `10 Hz` and align MPPI `model_dt: 0.1 s`.
- [x] Execute and document the `v2.0` automated patrol benchmark (`100%` success rate, `169.0 s` mean cycle).

### Phase 2 — Fast 2D Simulation & RL Environment (`v3.0` — Day 14)
- [ ] Create a lightweight **Gymnasium 2D** Python environment mirroring the `v2.0` robot:
  - Differential-drive kinematics (`0.50 × 0.36 m` footprint, max linear/angular velocities matching Nav2).
  - Simulated 2D LiDAR rays matching `/scan` angular range and max distance.
  - Static and dynamic obstacles mimicking the inspection arena.
- [ ] Design the **Observation Space** (normalized LiDAR bins + distance/heading error to goal + previous velocities).
- [ ] Design the **Action Space** (continuous `[v, w]` velocity commands).
- [ ] Engineer the **Reward Function** (goal progress, arrival bonus, collision penalty, smoothness penalty for angular jitter).

### Phase 3 — PPO Training & Evaluation (`v3.0` — Day 15)
- [ ] Train a **PPO (Proximal Policy Optimization)** agent using **`Stable-Baselines3`**.
- [ ] Log training metrics (episode reward, success rate, collision rate, entropy loss) with **TensorBoard**.
- [ ] Validate generalization across randomized start/goal poses and unseen obstacle layouts.
- [ ] Export the best trained policy (`ppo_inspection_policy.zip`).

### Phase 4 — ROS 2 Deployment & Head-to-Head Benchmark (`v3.0` — Day 16)
- [ ] Implement a dedicated ROS 2 Jazzy node (`ppo_controller_node.py`):
  - Subscribes to `/scan` and `/odom` (or AMCL pose).
  - Runs inference using `ppo_inspection_policy.zip` at `10 Hz`.
  - Publishes `/cmd_vel` directly into the existing **Gazebo Harmonic** `v2.0` simulation.
- [ ] Add a safety wrapper (emergency stop threshold compatible with `collision_monitor`).
- [ ] Run the exact same **5-trial patrol benchmark** (`Station A → B → C → Origin`) and compare **Nav2 (MPPI)** vs **RL (PPO)** on:
  - Success Rate (%)
  - Mean Cycle Time (s)
  - Mean Positional Error (m)
  - Recoveries / Collisions

---

## 4. Quick Commands Reference

```bash
# Build & source workspace
cd ~/inspection_ws
colcon build --symlink-install
source install/setup.bash

# Launch full v2.0 simulation (Gazebo Harmonic + RViz2 + Nav2 + OpenCV)
ros2 launch inspection_robot_bringup full_system.launch.py

# Run a single patrol mission without restarting Gazebo/RViz2
ros2 run inspection_robot_mission mission_manager

# View v2.0 benchmark results
cat ~/inspection_ws/benchmark_v2.csv
```