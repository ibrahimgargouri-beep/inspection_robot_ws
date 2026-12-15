# README — Days 5, 6 & 7: SLAM Mapping, AMCL Localization & Nav2 Stack

**Project:** Autonomous 3D Industrial Inspection Robot (ROS 2 Jazzy, Gazebo Harmonic, Nav2)  
**Target Directory:** `~/inspection_ws/docs/`  
**Milestone Tags:** `v0.3-slam` (Day 5), `v0.4-nav` (Day 7)

This document details the implementation and experimental validation of autonomous indoor mapping, probabilistic localization, and path planning/control using **SLAM Toolbox**, **AMCL**, and the **Nav2** navigation stack.

---

## Table of Contents

1. Objectives & Achieved Deliverables
2. Core Navigation & Localization Concepts
3. Package & File Architecture
4. Configuration & Launch Walkthrough
5. Experimental Validation & Quantitative Results
6. Essential Execution & Diagnostic Commands
7. Troubleshooting Log & Lessons Learned
8. Self-Assessment Quiz

---

## 1. Objectives & Achieved Deliverables

- **Day 5 (2D Occupancy Grid Mapping):** Mapped the entire $8\text{ m} \times 8\text{ m}$ industrial environment using `slam_toolbox` and saved the static map (`industrial_map.pgm` + `industrial_map.yaml`). Tagged as **`v0.3-slam`**.
- **Day 6 (Probabilistic Localization):** Served the saved map via `map_server` and localized the robot using **AMCL**, achieving **$1.7\text{ cm}$** position accuracy and **$0.04^\circ$** heading accuracy against Gazebo ground truth.
- **Day 7 (Autonomous Navigation):** Deployed the full **Nav2** stack (`planner_server`, `controller_server`, `behavior_server`, `bt_navigator`) and validated end-to-end autonomous navigation across all 3 inspection stations plus return to origin ($4/4$ `SUCCEEDED`). Tagged as **`v0.4-nav`**.

---

## 2. Core Navigation & Localization Concepts

| Term | Technical Explanation |
|---|---|
| **SLAM** | *Simultaneous Localization and Mapping*: builds an occupancy grid map while estimating the robot's trajectory in real time |
| **`map_server`** | Lifecycle node that loads a saved `.yaml`/`.pgm` map and publishes it on `/map` |
| **AMCL** | *Adaptive Monte Carlo Localization*: particle filter estimating the robot's 2D pose on a known map by matching `/scan` rays against map walls |
| **Lifecycle Node** | Managed ROS 2 node transitioning through deterministic states (`unconfigured` $\rightarrow$ `inactive` $\rightarrow$ `active [3]`) |
| **Costmap (Global & Local)** | 2D grid encoding free space, lethal obstacles, and inflated safety margins for path planning and obstacle avoidance |
| **Inflation Layer** | Expands obstacle costs outward by `inflation_radius` so planned trajectories maintain safe clearance |
| **Planner vs. Controller** | The **Planner** computes a collision-free global path (`/plan`); the **Controller** tracks that path by publishing velocity commands (`/cmd_vel`) |
| **BT Navigator** | *Behavior Tree Navigator*: coordinates planning, path tracking, and recovery behaviors (spin, backup, wait) |
| **Quaternion** | 4D orientation representation $(x, y, z, w)$ used by ROS 2 poses; for planar yaw $\psi$: $(0, 0, \sin(\psi/2), \cos(\psi/2))$ |

> **Critical Rule:** Never run `slam_toolbox` and `amcl` simultaneously. Both nodes broadcast the `map -> odom` transform, causing severe TF tree conflicts.

---

## 3. Package & File Architecture

```text
src/inspection_robot_description/
└── rviz/
    ├── slam.rviz                    # RViz2 profile for SLAM mapping and AMCL particle cloud
    └── nav.rviz                     # RViz2 profile for Nav2 global/local costmaps and planned paths

src/inspection_robot_navigation/
├── config/
│   ├── slam_params.yaml             # SLAM Toolbox configuration (Day 5)
│   ├── localization.yaml            # map_server and AMCL parameters (Day 6)
│   └── nav2_params.yaml             # Tuned Nav2 parameters (Day 7)
├── launch/
│   ├── slam.launch.py               # Starts online asynchronous SLAM mapping
│   ├── localization.launch.py       # Starts map_server, AMCL, and lifecycle_manager_localization
│   └── navigation.launch.py         # Launches full Nav2 bringup stack with saved map
├── maps/
│   ├── industrial_map.yaml          # Map metadata (resolution: 0.05 m/px, origin)
│   └── industrial_map.pgm           # Grayscale occupancy grid image
├── CMakeLists.txt
└── package.xml

docs/
├── localization.png                 # RViz2 screenshot of converged AMCL particles
├── nav_day7.md                      # Day 7 navigation validation table
├── nav_path.png                     # RViz2 screenshot of global path planning
└── nav_station.png                  # Gazebo screenshot of robot docked at inspection station
```

---

## 4. Configuration & Launch Walkthrough

### 4.1 Complete TF2 Transform Hierarchy

```text
map  --(SLAM or AMCL)-->  odom  --(Gazebo DiffDrive)-->  base_link  --(robot_state_publisher)-->  sensors
```

- `odom -> base_link` provides smooth, high-frequency local motion tracking.
- `map -> odom` eliminates cumulative odometry drift by aligning LiDAR scans to the static map.

### 4.2 AMCL Localization (`localization.yaml`)

```yaml
amcl:
  ros__parameters:
    use_sim_time: true
    global_frame_id: map
    odom_frame_id: odom
    base_frame_id: base_link
    scan_topic: scan
    laser_max_range: 8.0
    set_initial_pose: true
    initial_pose: {x: 0.0, y: 0.0, z: 0.0, yaw: 0.0}
```

### 4.3 Robot-Specific Nav2 Parameters (`nav2_params.yaml`)

| Parameter | Configured Value | Purpose |
|---|---|---|
| `robot_base_frame` / `base_frame_id` | `base_link` | Aligns costmaps and AMCL with our URDF root frame |
| `robot_radius` | `0.26` m | Circumscribed footprint radius of the robot chassis + wheels |
| `inflation_radius` | `0.45` m | Safety buffer around walls and industrial crates |
| `laser_max_range` | `8.0` m | Matches the simulated 2D GPU LiDAR maximum range |

---

## 5. Experimental Validation & Quantitative Results

### 5.1 Localization Accuracy Benchmark (Day 6)

Comparison between Gazebo ground-truth pose (`gz model -m inspection_robot -p`) and estimated TF pose (`ros2 run tf2_ros tf2_echo map base_link`) after driving across the arena:

| Metric | Gazebo Ground Truth | TF2 (`map -> base_link`) | Error | Target Threshold |
|---|---|---|---|---|
| **Position $x$** | $1.5175\text{ m}$ | $1.5140\text{ m}$ | $0.35\text{ cm}$ | — |
| **Position $y$** | $-1.2327\text{ m}$ | $-1.2160\text{ m}$ | $1.70\text{ cm}$ | — |
| **Euclidean Position Error** | — | — | **$1.7\text{ cm}$** | $< 15.0\text{ cm}$ |
| **Heading (Yaw)** | $-94.02^\circ$ | $-94.07^\circ$ | **$0.04^\circ$** | $< 5.0^\circ$ |

### 5.2 Initial Station-to-Station Navigation Benchmark (Day 7)

Evaluated using Nav2's default goal tolerances (`xy_goal_tolerance: 0.25 m`, `yaw_goal_tolerance: 0.25 rad` $\approx 14.3^\circ$):

| Target Station | Goal $(x, y, \text{yaw})$ | Quaternion $(z, w)$ | Status | Duration | Pos Error | Yaw Error | Notes |
|---|---|---|---|---|---|---|---|
| **Station A** | $(2.6,\ -2.5,\ 0^\circ)$ | $(0.0,\ 1.0)$ | `SUCCEEDED` | $12.2\text{ s}$ | $7.8\text{ cm}$ | $-7.7^\circ$ | Smooth trajectory, minor final heading alignment |
| **Station B** | $(-2.6,\ 2.5,\ 180^\circ)$ | $(1.0,\ 0.0)$ | `SUCCEEDED` | $24.2\text{ s}$ | $12.8\text{ cm}$ | $-6.8^\circ$ | Full diagonal traversal with clean obstacle clearance |
| **Station C** | $(0.0,\ 2.6,\ 90^\circ)$ | $(0.7071,\ 0.7071)$ | `SUCCEEDED` | $17.7\text{ s}$ | $18.9\text{ cm}$ | $-3.6^\circ$ | Direct approach, stopped early within $25\text{ cm}$ tolerance |
| **Return** | $(0.0,\ 0.0,\ 0^\circ)$ | $(0.0,\ 1.0)$ | `SUCCEEDED` | $20.9\text{ s}$ | $6.4\text{ cm}$ | $-7.4^\circ$ | Clean return to origin |

- **Overall Success Rate:** $4 / 4$ (**$100\%$**)

---

## 6. Essential Execution & Diagnostic Commands

```bash
# Terminal 1: Start Gazebo simulation
source ~/inspection_ws/install/setup.bash
ros2 launch inspection_robot_gazebo sim.launch.py

# Terminal 2: Start Nav2 localization & navigation stack
source ~/inspection_ws/install/setup.bash
ros2 launch inspection_robot_navigation navigation.launch.py

# Terminal 3: Start RViz2 with Nav2 display config
source ~/inspection_ws/install/setup.bash
ros2 run rviz2 rviz2 -d ~/inspection_ws/src/inspection_robot_description/rviz/nav.rviz --ros-args -p use_sim_time:=true

# Terminal 4: Verify lifecycle states & send a test goal to Station A
ros2 lifecycle get /amcl
ros2 lifecycle get /bt_navigator
time ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose "{pose: {header: {frame_id: map}, pose: {position: {x: 2.6, y: -2.5, z: 0.0}, orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}}}}"

# Query Gazebo ground-truth robot pose
gz model -m inspection_robot -p
```

---

## 7. Troubleshooting Log & Lessons Learned

| Issue | Root Cause | Solution |
|---|---|---|
| `robot.urdf.xacro` overwritten in commit `d930883` | Full file replacement removed `gazebo.xacro` include and front caster | Backed up workspace, stashed untracked files, and ran `git revert d930883` |
| Windows `*:Zone.Identifier` files tracked by Git | Alternate Data Streams generated when dragging files from Windows Explorer into WSL | Removed via `git rm` and added `*Zone.Identifier` to `.gitignore` |
| `Waiting for transform map -> base_link` at startup | Normal 1–2 second delay before `map_server` and AMCL finish activating | Wait for `Managed nodes are active` before running `tf2_echo` |
| Position error up to $18.9\text{ cm}$ at Station C | Default Nav2 `xy_goal_tolerance` is $0.25\text{ m}$ ($25\text{ cm}$) | Expected behavior; tightened to $8\text{ cm}$ on Day 8 |

---

## 8. Self-Assessment Quiz

1. **Why is running `slam_toolbox` and `amcl` simultaneously prohibited?**  
   *Answer:* Both broadcast the `map -> odom` transform, creating conflicting parent-child edges in the TF2 tree.
2. **What is the difference between `odom -> base_link` and `map -> odom`?**  
   *Answer:* `odom -> base_link` tracks continuous local wheel motion (subject to drift), while `map -> odom` corrects global drift against the static map.
3. **What does `active [3]` indicate when querying `ros2 lifecycle get /amcl`?**  
   *Answer:* The lifecycle node has completed configuration and activation and is actively processing sensor scans.
4. **Which quaternion represents a $180^\circ$ ($\pi\text{ rad}$) rotation around the $Z$-axis?**  
   *Answer:* $(x = 0, y = 0, z = 1, w = 0)$, since $\sin(\pi/2) = 1$ and $\cos(\pi/2) = 0$.
5. **Why did the robot stop $18.9\text{ cm}$ short of Station C on Day 7?**  
   *Answer:* Because the default Nav2 `xy_goal_tolerance` was $0.25\text{ m}$ ($25\text{ cm}$), so the controller considered the goal reached as soon as the robot entered that radius.