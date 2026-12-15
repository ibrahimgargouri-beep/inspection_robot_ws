# README — Days 3 & 4: Gazebo Harmonic Simulation, Physics & Sensors

**Project:** Autonomous 3D Industrial Inspection Robot (ROS 2 Jazzy, Gazebo Harmonic, Nav2)  
**Target Directory:** `~/inspection_ws/docs/`  
**Milestone Tag:** `v0.2-gazebo`

This document covers the full transition from a static kinematic URDF model to a physically simulated mobile robot operating inside an industrial Gazebo Harmonic environment with real-time sensor streams bridged to ROS 2.

---

## Table of Contents

1. Objectives & Achieved Deliverables
2. Core Simulation Concepts
3. Package & File Architecture
4. Physics, Actuation & Sensor Configuration
5. Industrial World & Inspection Stations
6. Essential Execution & Diagnostic Commands
7. Troubleshooting Log & Lessons Learned
8. Self-Assessment Quiz

---

## 1. Objectives & Achieved Deliverables

- **Physics-Enabled Differential Drive Robot:** Upgraded `robot.urdf.xacro` with `<collision>` geometries, analytical `<inertial>` tensors, and dual front/rear passive caster wheels for static stability.
- **Industrial Warehouse Environment:** Built an $8\text{ m} \times 8\text{ m}$ enclosed Gazebo Harmonic world (`industrial_world.sdf`) containing structural obstacles and three color-coded inspection stations: **Station A** (Red), **Station B** (Green), and **Station C** (Blue).
- **Full Sensor Suite & Bridge:** Integrated a 2D GPU LiDAR, an RGB-D depth camera, a 6-axis IMU, and wheel odometry, bridged bidirectionally to ROS 2 via `ros_gz_bridge`.
- **Version Control:** Committed and tagged as **`v0.2-gazebo`**.

---

## 2. Core Simulation Concepts

| Term | Technical Explanation |
|---|---|
| **Gazebo Harmonic** | Physics and sensor simulation engine computing rigid-body dynamics, contacts, and ray-traced/rendered sensor data |
| **SDF (Simulation Description Format)** | XML format describing the simulation world, lighting, physics solver, static walls, and target props |
| **Gazebo System Plugins** | Shared libraries loaded inside `<gazebo>` tags to simulate actuators (`DiffDrive`) and sensor hardware (`Sensors`) |
| **`ros_gz_bridge`** | Bidirectional transport node translating Gazebo Ignition/Gz messages (`gz.msgs.*`) into ROS 2 messages (`sensor_msgs`, `nav_msgs`, `geometry_msgs`) |
| **`<collision>` & `<inertial>`** | Mandatory URDF tags defining contact bounds and mass/moment-of-inertia matrices; without them, links fall through the floor or fail to spawn |
| **`use_sim_time`** | Parameter instructing ROS 2 nodes to synchronize timers and TF lookups to Gazebo's `/clock` topic rather than wall-clock system time |
| **Wheel Odometry** | Dead-reckoning pose estimate integrated from wheel encoder velocities; smooth locally, but accumulates drift over time due to slip |

---

## 3. Package & File Architecture

```text
src/inspection_robot_description/
├── urdf/
│   ├── robot.urdf.xacro         # Chassis, wheels, dual casters, inertial macros, sensor links
│   └── gazebo.xacro             # Gazebo Harmonic DiffDrive, LiDAR, RGB-D camera, and IMU plugins
└── rviz/
    └── sim.rviz                 # RViz2 profile displaying RobotModel, TF, LaserScan, and Camera feeds

src/inspection_robot_gazebo/
├── worlds/
│   └── industrial_world.sdf     # 8m x 8m warehouse environment with obstacles and 3 inspection stations
├── config/
│   ├── bridge.yaml              # Topic-by-topic mapping between Gazebo and ROS 2
│   └── stations.yaml            # Ground-truth coordinates (x, y, yaw) for Stations A, B, and C
├── launch/
│   └── sim.launch.py            # Launches Gazebo, spawns robot, starts robot_state_publisher & bridge
├── CMakeLists.txt
└── package.xml
```

---

## 4. Physics, Actuation & Sensor Configuration

### 4.1 Physical Robot Upgrades (`robot.urdf.xacro`)

Every physical link includes `<visual>`, `<collision>`, and `<inertial>` blocks computed via analytical Xacro inertia macros (solid box, solid cylinder, solid sphere). Adding a second passive caster wheel at the front eliminated a $14^\circ$ forward pitch tilt observed during acceleration and braking.

### 4.2 Differential Drive Controller (`gazebo.xacro`)

```xml
<plugin filename="gz-sim-diff-drive-system" name="gz::sim::systems::DiffDrive">
  <left_joint>left_wheel_joint</left_joint>
  <right_joint>right_wheel_joint</right_joint>
  <wheel_separation>${2*wheel_offset_y}</wheel_separation>
  <wheel_radius>${wheel_radius}</wheel_radius>
  <topic>cmd_vel</topic>
  <odom_topic>odom</odom_topic>
  <tf_topic>tf</tf_topic>
  <frame_id>odom</frame_id>
  <child_frame_id>base_link</child_frame_id>
</plugin>
```

The differential drive kinematics convert linear velocity $v$ and angular velocity $\omega$ into left and right wheel surface velocities ($L = 0.30\text{ m}$):

$$v_{\text{left}} = v - \frac{\omega \cdot L}{2}, \qquad v_{\text{right}} = v + \frac{\omega \cdot L}{2}$$

### 4.3 Simulated Sensors (`gazebo.xacro`)

| Sensor | Frame ID | Gazebo Sensor Type | Key Specifications |
|---|---|---|---|
| **2D LiDAR** | `laser_frame` | `gpu_lidar` | $360$ samples ($360^\circ$), $10\text{ Hz}$, range $0.12\text{ m}$ to $8.0\text{ m}$ |
| **RGB-D Camera** | `camera_link` / `camera_optical_frame` | `rgbd_camera` | $640 \times 480$ px, $15\text{ Hz}$, $60^\circ$ horizontal FOV, `32FC1` metric depth |
| **IMU** | `imu_link` | `imu` | $100\text{ Hz}$ linear acceleration & angular velocity with Gaussian noise |

### 4.4 ROS 2 – Gazebo Bridge (`bridge.yaml`)

| ROS 2 Topic | Message Type | Direction | Description |
|---|---|---|---|
| `/clock` | `rosgraph_msgs/msg/Clock` | `GZ_TO_ROS` | Simulation time synchronization |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | `ROS_TO_GZ` | Velocity commands to `DiffDrive` |
| `/odom` | `nav_msgs/msg/Odometry` | `GZ_TO_ROS` | Wheel odometry estimate |
| `/tf` | `tf2_msgs/msg/TFMessage` | `GZ_TO_ROS` | Dynamic `odom -> base_link` transform |
| `/joint_states` | `sensor_msgs/msg/JointState` | `GZ_TO_ROS` | Left/right wheel angular positions |
| `/scan` | `sensor_msgs/msg/LaserScan` | `GZ_TO_ROS` | 2D LiDAR planar distance scan |
| `/camera/image_raw` | `sensor_msgs/msg/Image` | `GZ_TO_ROS` | RGB color image stream |
| `/camera/depth/image_raw` | `sensor_msgs/msg/Image` | `GZ_TO_ROS` | Metric depth map (meters) |
| `/camera/camera_info` | `sensor_msgs/msg/CameraInfo` | `GZ_TO_ROS` | Camera intrinsic calibration matrix $K$ |
| `/imu` | `sensor_msgs/msg/Imu` | `GZ_TO_ROS` | Inertial measurements |

---

## 5. Industrial World & Inspection Stations (`stations.yaml`)

| Inspection Station | Visual Marker | Target $x$ (m) | Target $y$ (m) | Target Yaw (rad) |
|---|---|---|---|---|
| **Station A** | Red Box | `2.6` | `-2.5` | `0.0` ($0^\circ$) |
| **Station B** | Green Box | `-2.6` | `2.5` | `3.14159` ($180^\circ$) |
| **Station C** | Blue Box | `0.0` | `2.6` | `1.5708` ($90^\circ$) |

---

## 6. Essential Execution & Diagnostic Commands

```bash
# Build and source workspace
cd ~/inspection_ws
colcon build --symlink-install
source install/setup.bash

# Terminal 1: Launch Gazebo Harmonic simulation
ros2 launch inspection_robot_gazebo sim.launch.py

# Terminal 2: Launch RViz2 with simulation clock
source ~/inspection_ws/install/setup.bash
ros2 run rviz2 rviz2 -d ~/inspection_ws/src/inspection_robot_description/rviz/sim.rviz --ros-args -p use_sim_time:=true

# Terminal 3: Keyboard teleoperation
source ~/inspection_ws/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard

# Emergency stop command
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{}"

# Sensor & topic diagnostics
ros2 topic list
ros2 topic hz /scan
gz topic -l
```

---

## 7. Troubleshooting Log & Lessons Learned

| Issue | Root Cause | Solution |
|---|---|---|
| Gazebo crashes with `Segmentation fault` | NVIDIA WSL2 OpenGL driver conflict | Prefix launch with `LIBGL_ALWAYS_SOFTWARE=1` when hardware rendering fails |
| `/scan` not publishing | Simulation process paused or not started | Ensure `-r` flag is passed to `gz sim` in `sim.launch.py` |
| Depth image appears completely black in RViz2 | `32FC1` float values in meters exceed default `[0, 1]` display normalization | Verify non-zero meter values via `ros2 topic echo` and adjust RViz2 depth display range |
| Robot chassis pitched forward by $14^\circ$ | Single rear caster left front center of mass unsupported | Added a symmetrical front passive caster wheel; verified level pitch via `/imu` (`x ≈ 0.01 m/s²` vs `-2.44 m/s²`) |

> **Key Engineering Lesson:** Always validate physical behavior quantitatively using sensor telemetry—the IMU linear acceleration along $X$ immediately revealed and confirmed the elimination of chassis tilt.

---

## 8. Self-Assessment Quiz

1. **What is the role of `ros_gz_bridge`?**  
   *Answer:* It translates messages bidirectionally between Gazebo transport topics and ROS 2 topics.
2. **Why are `<collision>` and `<inertial>` required in addition to `<visual>`?**  
   *Answer:* `<visual>` only renders graphics; `<collision>` defines physical contact geometry and `<inertial>` defines mass and inertia tensors for rigid-body dynamics.
3. **Why must `use_sim_time:=true` be enabled across all nodes?**  
   *Answer:* So every node synchronizes its timestamps and TF lookups to Gazebo's simulated `/clock` rather than real-world wall time.
4. **How does a differential drive robot turn in place?**  
   *Answer:* By driving the left and right wheels at equal speeds in opposite directions ($v = 0, \omega \neq 0$).
5. **Why does wheel odometry drift over long trajectories?**  
   *Answer:* Small numerical integration errors, wheel slip, and caster friction accumulate over time without an external global reference.