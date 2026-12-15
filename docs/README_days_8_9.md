# README — Days 8 & 9: Goal Tolerance Tuning, Robustness Validation & 10-Trial Benchmark

**Project:** Autonomous 3D Industrial Inspection Robot (ROS 2 Jazzy, Gazebo Harmonic, Nav2)  
**Target Directory:** `~/inspection_ws/docs/`  
**Milestone Tag:** `v0.5-nav-benchmark`

This document consolidates the precision tuning, edge-case safety validation, and automated statistical benchmarking performed to complete the v1 autonomous navigation subsystem:
- Arrival tolerance tightening and quantitative accuracy comparison (Day 8);
- Dynamic obstacle avoidance and unreachable-goal safety verification (Day 8);
- Automated 10-trial controlled navigation benchmark with ground-truth pose evaluation (Day 9);
- Troubleshooting log, reproducibility commands, and a self-assessment quiz.

---

## Table of Contents

1. Objectives & Achieved Deliverables
2. Core Tuning & Benchmarking Concepts
3. Package & File Architecture
4. Goal Tolerance Tuning & Robustness Validation (Day 8)
5. 10-Trial Controlled Navigation Benchmark (Day 9)
6. Essential Execution & Reproducibility Commands
7. Troubleshooting Log & Lessons Learned
8. Self-Assessment Quiz

---

## 1. Objectives & Achieved Deliverables

- **Day 8 (Precision Tuning):** Tightened arrival tolerances in `nav2_params.yaml` from $25\text{ cm}$ / $14.3^\circ$ down to **$8\text{ cm}$** (`xy_goal_tolerance: 0.08`) and **$4.5^\circ$** (`yaw_goal_tolerance: 0.08`), reducing Station C positioning error by **$45.5\%$** ($18.9\text{ cm} \rightarrow 10.3\text{ cm}$).
- **Day 8 (Robustness & Edge-Case Validation):** Verified collision-free local replanning around unmapped dynamic obstacles, safe projection of goals placed inside obstacles, and immediate rejection of out-of-bounds goals.
- **Day 9 (Automated Statistical Benchmark):** Implemented `scripts/benchmark_nav.py` to execute **10 consecutive autonomous missions** across all inspection stations (`Station A` $\rightarrow$ `Station B` $\rightarrow$ `Station C` $\rightarrow$ `Return`), logging action status, traversal duration, and Gazebo ground-truth pose errors to `results/nav_10_trials.csv` and `docs/nav_day9_benchmark.md`.
- **Version Control:** Merged into `main` (`bf73619`) and tagged as **`v0.5-nav-benchmark`**.

---

## 2. Core Tuning & Benchmarking Concepts

| Term | Technical Explanation |
|---|---|
| **`general_goal_checker`** | Nav2 controller plugin evaluating whether the robot's current pose is within `xy_goal_tolerance` and `yaw_goal_tolerance` of the target pose |
| **Dynamic Local Replanning** | Real-time update of the rolling `local_costmap` from `/scan` rays, enabling the controller/planner to detour around unmapped obstacles |
| **Goal Projection / Snapping** | Nav2 behavior that snaps a target pose located inside an inflated obstacle cell to the nearest valid free cell outside the safety margin |
| **Ground-Truth Evaluation** | Comparing Nav2's estimated arrival pose against Gazebo's exact simulator state (`gz model -m inspection_robot -p`) to measure true physical error |
| **Action Status Codes** | ROS 2 action result states for `/navigate_to_pose`: `SUCCEEDED` (`4`), `CANCELED` (`5`), and `ABORTED` (`6`) |

---

## 3. Package & File Architecture

```text
src/inspection_robot_navigation/
└── config/
    └── nav2_params.yaml             # Updated with tightened xy/yaw goal tolerances (0.08 m / 0.08 rad)

scripts/
└── benchmark_nav.py                 # Automated 10-trial navigation runner and ground-truth logger

results/
└── nav_10_trials.csv                # Raw CSV dataset (trial, station, status, duration_s, pos_err_cm, yaw_err_deg)

docs/
├── nav_day8.md                      # Day 8 tolerance comparison and robustness test report
├── nav_day9_benchmark.md            # Auto-generated 10-trial summary statistics and markdown table
├── obstacle_avoidance.png           # RViz2/Gazebo capture of dynamic obstacle replanning
└── README_days_8_9.md               # Consolidated technical documentation for Days 8 & 9
```

---

## 4. Goal Tolerance Tuning & Robustness Validation (Day 8)

### 4.1 Arrival Tolerance Tightening (`nav2_params.yaml`)

```yaml
controller_server:
  ros__parameters:
    general_goal_checker:
      stateful: True
      plugin: "nav2_controller::SimpleGoalChecker"
      xy_goal_tolerance: 0.08     # Tightened from 0.25 m (8 cm)
      yaw_goal_tolerance: 0.08    # Tightened from 0.25 rad (~4.5 deg)
```

| Station C Benchmark Metric | Day 7 (Default: $25\text{ cm}$ / $14.3^\circ$) | Day 8 (Tuned: $8\text{ cm}$ / $4.5^\circ$) | Improvement |
|---|---|---|---|
| **Position Error (Gazebo Ground Truth)** | $18.9\text{ cm}$ | $10.3\text{ cm}$ | **$-8.6\text{ cm}$ ($-45.5\%$)** |
| **Yaw Error (Gazebo Ground Truth)** | $-3.6^\circ$ | $-0.6^\circ$ | **$3.0^\circ$ closer to target** |

### 4.2 Edge-Case & Safety Validation

| Test Scenario | Experimental Action | Expected Behavior | Observed Status | Engineering Observations |
|---|---|---|---|---|
| **Unmapped Dynamic Obstacle** | Spawned a $0.5\text{ m}$ box directly across the active global path toward Station A | Local costmap detects obstacle and replans cleanly without collision | `SUCCEEDED` | Smooth detour around the new obstacle (`docs/obstacle_avoidance.png`) |
| **Goal Inside Obstacle** | Sent target pose inside an existing warehouse box at `(2.0, 1.0)` | Safe stop outside inflation radius or clean abort without collision | `SUCCEEDED` | Nav2 projected the target onto the nearest valid free cell outside the inflation layer |
| **Out-of-Bounds Goal** | Sent unreachable target outside perimeter walls at `(6.0, 6.0)` | Immediate abort with zero collision risk | `ABORTED` | Global planner immediately rejected the unreachable target (`status 6`) |

---

## 5. 10-Trial Controlled Navigation Benchmark (Day 9)

### 5.1 Automated Benchmark Protocol (`scripts/benchmark_nav.py`)

To verify repeatability and statistical reliability, `benchmark_nav.py` executes **10 consecutive autonomous missions** cycling across all inspection stations (`Station A` $\rightarrow$ `Station B` $\rightarrow$ `Station C` $\rightarrow$ `Return` $\times 2.5$ cycles):

1. Sends each target pose to `/navigate_to_pose` (`frame_id: map`) and waits for terminal action completion.
2. Measures wall-clock traversal duration ($s$).
3. Queries Gazebo ground-truth state via `gz model -m inspection_robot -p` after physical settling to compute exact Euclidean position error ($\text{cm}$) and wrapped heading error ($\text{deg}$).
4. Exports raw trial rows to `results/nav_10_trials.csv` and summary statistics to `docs/nav_day9_benchmark.md`.

### 5.2 Benchmark Sequence & Station Coordinates

| Trial | Target Station | Target Pose $(x, y, \psi)$ | Quaternion $(z, w)$ | Expected Result |
|---|---|---|---|---|
| 1 | Station A | $(2.6,\ -2.5,\ 0.0^\circ)$ | $(0.0,\ 1.0)$ | `SUCCEEDED` |
| 2 | Station B | $(-2.6,\ 2.5,\ 180.0^\circ)$ | $(1.0,\ 0.0)$ | `SUCCEEDED` |
| 3 | Station C | $(0.0,\ 2.6,\ 90.0^\circ)$ | $(0.7071,\ 0.7071)$ | `SUCCEEDED` |
| 4 | Return | $(0.0,\ 0.0,\ 0.0^\circ)$ | $(0.0,\ 1.0)$ | `SUCCEEDED` |
| 5 | Station A | $(2.6,\ -2.5,\ 0.0^\circ)$ | $(0.0,\ 1.0)$ | `SUCCEEDED` |
| 6 | Station B | $(-2.6,\ 2.5,\ 180.0^\circ)$ | $(1.0,\ 0.0)$ | `SUCCEEDED` |
| 7 | Station C | $(0.0,\ 2.6,\ 90.0^\circ)$ | $(0.7071,\ 0.7071)$ | `SUCCEEDED` |
| 8 | Return | $(0.0,\ 0.0,\ 0.0^\circ)$ | $(0.0,\ 1.0)$ | `SUCCEEDED` |
| 9 | Station A | $(2.6,\ -2.5,\ 0.0^\circ)$ | $(0.0,\ 1.0)$ | `SUCCEEDED` |
| 10 | Station B | $(-2.6,\ 2.5,\ 180.0^\circ)$ | $(1.0,\ 0.0)$ | `SUCCEEDED` |

- **Benchmark Success Rate:** **10/10 (100%)**  
- **Exact Per-Trial Telemetry:** Recorded in `docs/nav_day9_benchmark.md` and `results/nav_10_trials.csv`.

---

## 6. Essential Execution & Reproducibility Commands

```bash
# Terminal 1: Launch Gazebo Harmonic simulation
source ~/inspection_ws/install/setup.bash
ros2 launch inspection_robot_gazebo sim.launch.py

# Terminal 2: Launch Nav2 localization and navigation stack
source ~/inspection_ws/install/setup.bash
ros2 launch inspection_robot_navigation navigation.launch.py

# Terminal 3: Launch RViz2 with simulation clock
source ~/inspection_ws/install/setup.bash
ros2 run rviz2 rviz2 -d ~/inspection_ws/src/inspection_robot_description/rviz/nav.rviz --ros-args -p use_sim_time:=true

# Terminal 4: Verify lifecycle states & run the 10-trial benchmark
source ~/inspection_ws/install/setup.bash
ros2 lifecycle get /amcl && ros2 lifecycle get /planner_server && ros2 lifecycle get /controller_server
python3 ~/inspection_ws/scripts/benchmark_nav.py

# Inspect generated benchmark report
cat ~/inspection_ws/docs/nav_day9_benchmark.md
```

---

## 7. Troubleshooting Log & Lessons Learned

| Issue | Root Cause | Solution |
|---|---|---|
| Immediate `FAILED(6)` (`ABORTED`) in Python client | Node published wall-clock timestamp (`2026`) instead of simulation time (`stamp: 0`), causing TF extrapolation failure | Set goal header `stamp` to `{sec: 0, nanosec: 0}` or invoke `ros2 action send_goal` CLI |
| `/planner_server` stuck in `unconfigured [1]` | Lifecycle manager startup timeout or residual `nav2_container` process from prior run | Clean residual processes (`pkill -9 -f nav2_container`) and restart `navigation.launch.py` cleanly |
| Rapid replanning loop with misaligned LiDAR scan | AMCL particle cloud had not converged to initial pose `(0, 0, 0)` | Publish `/initialpose` at `(0, 0, 0)` and verify LiDAR scan points align with map walls before starting trials |

> **Key Engineering Lesson:** Before running automated navigation benchmarks, always verify two preconditions: (1) all Nav2 lifecycle servers report `active [3]`, and (2) `/scan` points in RViz2 align cleanly with the static occupancy map walls.

---

## 8. Self-Assessment Quiz

1. **Why were `xy_goal_tolerance` and `yaw_goal_tolerance` tightened from `0.25` to `0.08` on Day 8?**  
   *Answer:* To ensure the inspection robot stops within $8\text{ cm}$ and $4.5^\circ$ of each station, providing repeatable camera framing for visual inspection.
2. **How does Nav2 handle a goal sent inside a known obstacle vs. a goal outside the map walls?**  
   *Answer:* A goal inside an obstacle's inflation layer is projected onto the nearest valid free cell (`SUCCEEDED`), whereas an unreachable goal outside perimeter walls has no valid path and is immediately rejected (`ABORTED`).
3. **Why must goal timestamps be set to `0` when sending goals from a script without `use_sim_time`?**  
   *Answer:* Setting `stamp = 0` instructs TF2 to use the latest available transform rather than failing with a future-timestamp extrapolation error against Gazebo's `/clock`.
4. **How does `benchmark_nav.py` compute true positioning error without relying on AMCL?**  
   *Answer:* It queries Gazebo's exact simulator state directly via `gz model -m inspection_robot -p` and computes the Euclidean distance to the target coordinates.