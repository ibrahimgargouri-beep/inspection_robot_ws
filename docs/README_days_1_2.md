# README — Days 1 & 2: Environment Setup, ROS 2 Fundamentals, URDF/Xacro & TF2

**Project:** Autonomous 3D Industrial Inspection Robot (ROS 2 Jazzy, Gazebo Harmonic, Nav2)  
**Target Directory:** `~/inspection_ws/docs/`  
**Milestone Tag:** `v0.1-model`

This guide consolidates all foundational knowledge and implementation details from the initial setup phase:
- Development environment configuration and daily startup workflow (Day 1);
- Core ROS 2 concepts, package architecture, nodes, topics, and launch files (Training Modules 1–8);
- Robot modeling with URDF/Xacro, coordinate frames with TF2, and visualization in RViz2 (Day 2);
- Troubleshooting log, Git version control workflow, project roadmap (v1/v2), and a self-assessment quiz.

---

## Table of Contents

1. Environment & Daily Startup Routine
2. Essential Linux Commands
3. Core ROS 2 Concepts Explained Simply
4. The Golden Development Workflow
5. Anatomy of a Python Package (`ament_python`)
6. Training Code Walkthrough (Line-by-Line)
7. ROS 2 Launch Files
8. Essential ROS 2 CLI Commands
9. Troubleshooting Log & Solutions
10. URDF & Xacro: Robot Description
11. Project Description Package (`inspection_robot_description`)
12. TF2: Robot Coordinate Frames
13. RViz2: Essential Configuration
14. Git Version Control
15. Storage & Workspace Management
16. Project Conventions & Roadmap (v1 / v2)
17. Progress Tracker
18. Self-Assessment Quiz
19. Technical Glossary

---

## 1. Environment & Daily Startup Routine

### 1.1 System Configuration

| Component | Specification |
|---|---|
| Operating System | Windows with Ubuntu 24.04 under **WSL2** |
| ROS 2 Distribution | **Jazzy Jalisco** (LTS, supported until 2029) |
| Physics Simulator | **Gazebo Harmonic** 8.15.0 (invoked via `gz sim`) |
| Visualization Tool | RViz2 |
| Code Editor | Windows VS Code connected to Ubuntu via the **WSL** extension |
| Graphics Hardware | NVIDIA RTX 4050 Laptop GPU with hardware acceleration (`D3D12` renderer) |

> **Important Rule:** Never mix modern Gazebo (`gz sim`) with legacy Gazebo Classic (`gazebo`). Any code or plugin referencing `gazebo_ros` is incompatible with ROS 2 Jazzy + Gazebo Harmonic.

### 1.2 Daily Startup Routine

1. Open **Windows Terminal** and select the **Ubuntu-24.04** profile.
2. Navigate to the workspace and launch VS Code:
   ```bash
   cd ~/inspection_ws
   code .
   ```
3. Confirm the bottom-left status badge in VS Code displays: **`WSL: Ubuntu-24.04`**.
4. Open the integrated terminal inside VS Code using **`Ctrl + ~`** (or **`Ctrl + ` `**).
5. In **every** terminal tab used for execution, source the workspace overlay:
   ```bash
   source ~/inspection_ws/install/setup.bash
   ```

*Shortcut:* In VS Code, use **File $\rightarrow$ Open Recent** and select `inspection_ws [WSL: Ubuntu-24.04]`.

### 1.3 Day 1 Verification Commands

```bash
gz sim --versions                       # Expected: 8.x (Harmonic)
glxinfo -B | grep "OpenGL renderer"     # Expected: D3D12 + NVIDIA GPU name
ros2 pkg prefix ros_gz_sim              # Expected: /opt/ros/jazzy
ros2 pkg prefix nav2_bringup
ros2 pkg prefix slam_toolbox
ros2 pkg prefix xacro
ros2 pkg prefix joint_state_publisher_gui
which check_urdf
```

- Seeing `llvmpipe` instead of `D3D12` indicates software rendering, which will severely degrade Gazebo simulation performance.
- Any `Package not found` error is resolved via `sudo apt install ros-jazzy-<package-name>` (replacing underscores with hyphens).

### 1.4 Environment Golden Rules

- Keep all ROS 2 workspaces inside the Ubuntu home directory (`~`), **never** inside `/mnt/c/...` (slow filesystem I/O and Linux permission conflicts).
- Paste commands **one at a time**. Pasting two commands on the same line causes the shell to concatenate them into a single invalid command.
- Environment sourcing (`source install/setup.bash`) is per-terminal; newly opened terminals do not inherit overlays from existing terminals.

---

## 2. Essential Linux Commands

| Command | Purpose | Example |
|---|---|---|
| `pwd` | Print current working directory | `pwd` |
| `ls` | List directory contents | `ls ~/inspection_ws` |
| `cd` | Change directory | `cd ~/inspection_ws/src` |
| `cd ..` | Move up one directory level | `cd ..` |
| `cd ~` | Return to user home directory | `cd ~` |
| `mkdir -p` | Create nested directories safely | `mkdir -p ~/inspection_ws/src` |
| `touch` | Create an empty file | `touch launch/pubsub.launch.py` |
| `cat` | Print file contents to stdout | `cat setup.cfg` |
| `grep` | Filter text matching a pattern | `ros2 pkg list \| grep py_pkg` |
| `chmod +x` | Grant executable permissions to a script | `chmod +x subscriber.py` |
| `mv` / `cp` | Move or copy files | `mv frames_*.pdf docs/` |
| `rm -rf` | **Permanently delete** files/folders (no trash) | `rm -rf build install log` |
| `source` | Load environment variables into current shell | `source install/setup.bash` |
| `echo` | Print text or environment variables | `echo $ROS_DISTRO` |
| `sudo` | Execute command with administrator privileges | `sudo apt install ...` |

### 2.1 System Root (`/`) vs. User Home (`~`)

| Attribute | System Root (`/`) | User Home (`~`) |
|---|---|---|
| Path | `/` | `/home/ibrahim` |
| Contents | OS & global packages (`/opt`, `/etc`, `/usr`) | Personal files and ROS 2 workspaces |
| Permissions | Root (`sudo`) required | Full user read/write access |

### 2.2 Writing Files Directly via Terminal (`heredoc`)

```bash
cat > path/to/file.txt << 'EOF'
line 1 content
line 2 content
EOF
```

- Overwrites the target file cleanly with exact formatting (close the file tab in VS Code first to avoid editor conflicts).

---

## 3. Core ROS 2 Concepts Explained Simply

| Concept | Real-World Analogy | Technical Definition |
|---|---|---|
| **Workspace** | A project binder | Top-level directory housing packages (`src/`, `build/`, `install/`, `log/`) |
| **Package** | A chapter in the binder | Modular software unit with dependencies, build files, nodes, and configs |
| **Node** | A specialized worker | Single-purpose executable process (e.g., sensor driver, planner, controller) |
| **Topic** | A radio frequency channel | Named communication bus for continuous, asynchronous data streams |
| **Message** | A standardized form | Strongly typed data structure (e.g., `String`, `LaserScan`, `Twist`) |
| **Publisher** | A broadcaster | Node that sends messages onto a topic |
| **Subscriber** | A listener | Node that receives messages from a topic |
| **Callback** | A reflex action | Function triggered automatically by ROS 2 upon an event (timer or message) |
| **Timer** | An alarm clock | Periodic trigger invoking a callback every $T$ seconds |
| **`spin`** | Staying on duty | Event loop keeping the node alive and dispatching callbacks |
| **Executable** | A launch button | Entry point registered in `setup.py` or `CMakeLists.txt` |
| **Launch File** | An orchestra conductor | Python/XML script starting and configuring multiple nodes simultaneously |

### 3.1 Publisher / Subscriber Architecture

```text
 first_publisher  ----->  topic /message_center  ----->  my_subscriber
 (publishes "Hello N")    (type: String)                 (logs "Hello N")
```

- Publishers and subscribers are decoupled: they only share the **topic name** and **message type**.
- Multiple publishers and subscribers can coexist on the same topic.

### 3.2 Communication Mechanisms (Topics vs. Services vs. Actions)

| Mechanism | Pattern | Use Case | Project Example |
|---|---|---|---|
| **Topic** | Continuous many-to-many stream | Sensor readings, velocity commands | `/scan`, `/odom`, `/cmd_vel` |
| **Service** | Synchronous request / response | Quick state changes, configuration | Lifecycle transitions, map saving |
| **Action** | Asynchronous goal + feedback + result | Long-running tasks with cancellation | `/navigate_to_pose` (Nav2) |

---

## 4. The Golden Development Workflow

```text
Ctrl+S  -->  cd ~/inspection_ws  -->  colcon build  -->  source install/setup.bash  -->  ros2 run / ros2 launch
```

| Step | Rationale |
|---|---|
| **`Ctrl + S`** | `colcon build` reads files from disk; unsaved tabs (`●` indicator) are ignored |
| **`cd ~/inspection_ws`** | `colcon build` must always be executed from the **workspace root** |
| **`colcon build`** | Compiles code and installs executables/assets into `install/` |
| **`source install/setup.bash`** | Registers newly built packages in the active terminal's environment |
| **`ros2 run` / `ros2 launch`** | Executes the node or multi-node launch description |

*Pro Tip:* Use `colcon build --symlink-install` so edits to existing Python and launch files take effect immediately without rebuilding. Adding **new** files still requires a fresh `colcon build`.

---

## 5. Anatomy of a Python Package (`ament_python`)

```text
py_pkg/
├── launch/
│   └── pubsub.launch.py
├── py_pkg/                  <-- Python source module
│   ├── __init__.py
│   ├── my_first_node.py
│   ├── first_publisher.py
│   └── subscriber.py
├── resource/
├── test/
├── package.xml
├── setup.cfg
└── setup.py
```

### 5.1 `setup.cfg` (Exact Content)

```ini
[develop]
script_dir=$base/lib/py_pkg
[install]
install_scripts=$base/lib/py_pkg
```

### 5.2 Complete `setup.py`

```python
import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'py_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ibrahim',
    maintainer_email='ibrahim@todo.todo',
    description='ROS 2 Python training package',
    license='Apache-2.0',
    extras_require={
        'test': ['pytest'],
    },
    entry_points={
        'console_scripts': [
            'my_node = py_pkg.my_first_node:main',
            'first_publisher = py_pkg.first_publisher:main',
            'subscriber_node = py_pkg.subscriber:main',
        ],
    },
)
```

### 5.3 Distinguishing Package, Executable, and Node Names

| Identifier | Example | Where Used |
|---|---|---|
| **Package Name** | `py_pkg` | `ros2 run py_pkg ...` |
| **Executable Name** | `first_publisher` | `ros2 run py_pkg first_publisher` (defined in `console_scripts`) |
| **Node Name** | `publisher_1` | `ros2 node list` (defined inside `super().__init__("publisher_1")`) |

---

## 6. Training Code Walkthrough (Line-by-Line)

### 6.1 Object-Oriented Publisher (`first_publisher.py`)

```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from example_interfaces.msg import String


class Publisher(Node):
    def __init__(self):
        super().__init__("publisher_1")
        self.pub = self.create_publisher(String, "message_center", 10)
        self.timer = self.create_timer(1.0, self.publish_message)
        self.counter = 0

    def publish_message(self):
        msg = String()
        msg.data = f"Hello {self.counter}"
        self.pub.publish(msg)
        self.get_logger().info(f"Published: {msg.data}")
        self.counter += 1


def main():
    rclpy.init()
    node = Publisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        rclpy.shutdown()


if __name__ == "__main__":
    main()
```

### 6.2 Object-Oriented Subscriber (`subscriber.py`)

```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from example_interfaces.msg import String


class Subscriber(Node):
    def __init__(self):
        super().__init__("my_subscriber")
        self.subscriber = self.create_subscription(
            String, "message_center", self.subscriber_callback, 10
        )

    def subscriber_callback(self, msg: String):
        self.get_logger().info(msg.data)


def main():
    rclpy.init()
    node = Subscriber()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        rclpy.shutdown()


if __name__ == "__main__":
    main()
```

---

## 7. ROS 2 Launch Files

```python
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    publisher = Node(
        package="py_pkg",
        executable="first_publisher",
        name="publisher_1",
    )
    subscriber = Node(
        package="py_pkg",
        executable="subscriber_node",
        name="my_subscriber",
        output="screen",
    )
    return LaunchDescription([publisher, subscriber])
```

- **Python packages (`ament_python`):** Install launch files via `data_files` in `setup.py`.
- **CMake packages (`ament_cmake`):** Install launch files via `install(DIRECTORY launch DESTINATION share/${PROJECT_NAME})` in `CMakeLists.txt`.

---

## 8. Essential ROS 2 CLI Commands

| Command | Description |
|---|---|
| `ros2 run <pkg> <exec>` | Run a single executable node |
| `ros2 launch <pkg> <file>` | Execute a launch description |
| `ros2 node list` | List all active nodes in the ROS graph |
| `ros2 topic list` | List all active topics |
| `ros2 topic echo /topic` | Print live messages published on `/topic` |
| `ros2 topic info /topic` | Inspect message type, publisher count, and subscriber count |
| `ros2 interface show <type>` | Display field structure of a message/service/action |
| `ros2 pkg list` | List all discoverable packages in the sourced overlay |
| `ros2 pkg executables <pkg>` | List registered executables inside a package |
| `ros2 daemon stop && ros2 daemon start` | Reset the ROS 2 CLI discovery daemon cache |
| `ros2 run tf2_tools view_frames` | Generate a PDF diagram of the active TF2 transform tree |
| `ros2 run tf2_ros tf2_echo <src> <dst>` | Print live translation and rotation between two frames |

---

## 9. Troubleshooting Log & Solutions

| Symptom | Root Cause | Resolution |
|---|---|---|
| `No executable found` | Missing entry in `setup.py` or build failure | Update `console_scripts`, run `colcon build`, verify with `ros2 pkg executables` |
| `Pair.__new__() missing 1 required positional argument` | Missing `=` inside a `console_scripts` string | Ensure every entry follows `'exec_name = pkg.module:main'` |
| `module has no attribute 'main'` | File built before saving or `def main():` indented | Press `Ctrl+S`, verify top-level indentation, rebuild |
| `does not contain 'generate_launch_description()'` | Empty launch file built before saving | Save file and rebuild |
| `Package '...' not found` | Forgot `source install/setup.bash` in current terminal | Source the workspace overlay |
| `Description Topic` empty in RViz2 | `robot_state_publisher` not running or wrong QoS | Verify `/robot_description` exists and set Durability Policy to `Transient Local` |
| `view_frames`: `"No tf data received"` | `robot_state_publisher` not launched | Start `display.launch.py` before running `view_frames` |

---

## 10. URDF & Xacro: Robot Description

### 10.1 Core URDF Elements & Conventions

- **Links:** Rigid physical components (chassis, wheels, sensors). Must have a single root link (`base_link`).
- **Joints:** Kinematic connections between `<parent>` and `<child>` links (`fixed`, `continuous`, `revolute`, `prismatic`).
- **REP-103 Coordinate Standard:** $+X$ forward, $+Y$ left, $+Z$ upward; distances in **meters**, angles in **radians**.
- **Xacro Features:** Parameter properties (`<xacro:property>`), math expressions (`${chassis_height/2}`), and reusable macros (`<xacro:macro>`).

### 10.2 Complete Robot Model (`robot.urdf.xacro`)

File: `src/inspection_robot_description/urdf/robot.urdf.xacro`

```xml
<?xml version="1.0"?>
<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="inspection_robot">

  <xacro:property name="pi" value="3.14159265359"/>
  <xacro:property name="chassis_length" value="0.4"/>
  <xacro:property name="chassis_width" value="0.25"/>
  <xacro:property name="chassis_height" value="0.1"/>
  <xacro:property name="wheel_radius" value="0.05"/>
  <xacro:property name="wheel_width" value="0.04"/>
  <xacro:property name="wheel_offset_y" value="0.15"/>

  <material name="blue"><color rgba="0.1 0.3 0.8 1"/></material>
  <material name="black"><color rgba="0.1 0.1 0.1 1"/></material>
  <material name="red"><color rgba="0.8 0.1 0.1 1"/></material>
  <material name="green"><color rgba="0.1 0.7 0.2 1"/></material>

  <!-- Chassis -->
  <link name="base_link">
    <visual>
      <origin xyz="0 0 ${chassis_height/2}"/>
      <geometry>
        <box size="${chassis_length} ${chassis_width} ${chassis_height}"/>
      </geometry>
      <material name="blue"/>
    </visual>
  </link>

  <!-- Differential Drive Wheel Macro -->
  <xacro:macro name="wheel" params="name y_pos reflect">
    <link name="${name}_wheel">
      <visual>
        <geometry>
          <cylinder radius="${wheel_radius}" length="${wheel_width}"/>
        </geometry>
        <material name="black"/>
      </visual>
    </link>
    <joint name="${name}_wheel_joint" type="continuous">
      <parent link="base_link"/>
      <child link="${name}_wheel"/>
      <origin xyz="0 ${y_pos} 0" rpy="${-reflect*pi/2} 0 0"/>
      <axis xyz="0 0 ${reflect}"/>
    </joint>
  </xacro:macro>

  <xacro:wheel name="left" y_pos="${wheel_offset_y}" reflect="1"/>
  <xacro:wheel name="right" y_pos="${-wheel_offset_y}" reflect="-1"/>

  <!-- Rear Caster -->
  <link name="caster_link">
    <visual>
      <geometry><sphere radius="${wheel_radius}"/></geometry>
      <material name="black"/>
    </visual>
  </link>
  <joint name="caster_joint" type="fixed">
    <parent link="base_link"/>
    <child link="caster_link"/>
    <origin xyz="-0.15 0 0"/>
  </joint>

  <!-- 2D LiDAR -->
  <link name="laser_frame">
    <visual>
      <geometry><cylinder radius="0.03" length="0.04"/></geometry>
      <material name="red"/>
    </visual>
  </link>
  <joint name="laser_joint" type="fixed">
    <parent link="base_link"/>
    <child link="laser_frame"/>
    <origin xyz="0.1 0 ${chassis_height + 0.02}"/>
  </joint>

  <!-- RGB-D Camera & Optical Frame -->
  <link name="camera_link">
    <visual>
      <geometry><box size="0.02 0.06 0.04"/></geometry>
      <material name="green"/>
    </visual>
  </link>
  <joint name="camera_joint" type="fixed">
    <parent link="base_link"/>
    <child link="camera_link"/>
    <origin xyz="0.2 0 0.05"/>
  </joint>

  <link name="camera_optical_frame"/>
  <joint name="camera_optical_joint" type="fixed">
    <parent link="camera_link"/>
    <child link="camera_optical_frame"/>
    <origin xyz="0 0 0" rpy="${-pi/2} 0 ${-pi/2}"/>
  </joint>

  <!-- IMU -->
  <link name="imu_link"/>
  <joint name="imu_joint" type="fixed">
    <parent link="base_link"/>
    <child link="imu_link"/>
    <origin xyz="0 0 0.05"/>
  </joint>

  <!-- Manipulator Mount Point (v2 Expansion) -->
  <link name="arm_mount"/>
  <joint name="arm_mount_joint" type="fixed">
    <parent link="base_link"/>
    <child link="arm_mount"/>
    <origin xyz="-0.1 0 0.1"/>
  </joint>

</robot>
```

### 10.3 Why Two Camera Frames (`camera_link` vs. `camera_optical_frame`)?

- **`camera_link`:** Follows the REP-103 robot body convention ($+X$ forward, $+Y$ left, $+Z$ up) for mechanical mounting.
- **`camera_optical_frame`:** Follows the computer vision optical standard ($+Z$ forward along the optical axis, $+X$ right, $+Y$ down) via `rpy="-pi/2 0 -pi/2"`, required for 2D-to-3D depth projection.

---

## 11. Project Description Package (`inspection_robot_description`)

### 11.1 `display.launch.py`

```python
import os
import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('inspection_robot_description')
    xacro_file = os.path.join(pkg_share, 'urdf', 'robot.urdf.xacro')
    rviz_config = os.path.join(pkg_share, 'rviz', 'display.rviz')
    robot_description = xacro.process_file(xacro_file).toxml()

    return LaunchDescription([
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_description}],
        ),
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_config],
            output='screen',
        ),
    ])
```

---

## 12. TF2: Robot Coordinate Frames

### 12.1 Day 2 Kinematic Tree

```text
base_link
├── left_wheel
├── right_wheel
├── caster_link
├── laser_frame
├── imu_link
├── arm_mount
└── camera_link
    └── camera_optical_frame
```

### 12.2 Target Full Navigation TF Tree

```text
map  -->  odom  -->  base_link  -->  (laser_frame, camera_link, imu_link, wheels, arm_mount)
```

- `/tf_static`: Fixed transforms published once by `robot_state_publisher`.
- `/tf`: Dynamic transforms (wheel rotations, odometry, localization) updated continuously.

---

## 13. RViz2: Essential Configuration

| Parameter | Setting | Reason |
|---|---|---|
| **Fixed Frame** | `base_link` (`map` during SLAM/Nav2) | Reference coordinate frame for rendering |
| **RobotModel $\rightarrow$ Description Source** | `Topic` | Subscribes to `/robot_description` |
| **Durability Policy** | `Transient Local` | Retrieves the latched URDF message published once at startup |
| **TF $\rightarrow$ Show Names** | Checked | Displays frame labels in the 3D viewport |

---

## 14. Git Version Control

- **Commit Convention:** `type: concise description` (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).
- **Ignored Artifacts (`.gitignore`):** `build/`, `install/`, `log/`, `__pycache__/`, `*.pyc`, `.venv/`, `.vscode/`, `*Zone.Identifier`.
- **Milestone Tagging:** `v0.1-model` marks the validated URDF/Xacro and TF2 model.

---

## 15. Storage & Workspace Management

```bash
df -h                     # Check disk space on Ubuntu root (/)
du -sh *                  # Check directory sizes in current folder
rm -rf build install log  # Clean build artifacts before a full rebuild
```

---

## 16. Project Conventions & Roadmap (v1 / v2)

### 16.1 Frozen Interfaces

- **Frames:** `map`, `odom`, `base_link`, `laser_frame`, `camera_link`, `camera_optical_frame`, `imu_link`, `arm_mount`.
- **Topics:** `/scan`, `/odom`, `/cmd_vel`, `/imu`, `/camera/image_raw`, `/camera/depth/image_raw`, `/camera/camera_info`.
- **Packages:** `inspection_robot_description`, `inspection_robot_gazebo`, `inspection_robot_navigation`, `inspection_robot_vision`.

### 16.2 Scope: v1 vs. v2

| v1 (Core Autonomous Inspection) | v2 (3D & Manipulation Expansion) |
|---|---|
| Differential drive mobile robot (URDF/Xacro) | 3D Point Cloud processing (PCL) |
| Industrial Gazebo Harmonic world with 3 stations | Robotic arm integration & MoveIt 2 |
| 2D LiDAR SLAM (`slam_toolbox`) & AMCL | EKF sensor fusion (Odometry + IMU) |
| Autonomous Nav2 navigation & 10-trial benchmark | Full behavior-tree mission executive |
| OpenCV RGB defect/marker detection | Deep learning detector (YOLO) |

---

## 17. Progress Tracker

| Day | Milestone | Status |
|---|---|---|
| 1 | Environment verification & ROS 2 fundamentals | Completed |
| 2 | URDF/Xacro model, TF2 tree, RViz2, Git (`v0.1-model`) | Completed |
| 3–4 | Gazebo Harmonic world, DiffDrive, LiDAR, RGB-D, IMU, ROS-Gz bridge | Next |
| 5–7 | SLAM Toolbox mapping, AMCL localization, Nav2 stack | Planned |
| 8–9 | Tolerance tuning, robustness tests, 10-trial benchmark | Planned |
| 10–14 | OpenCV perception, full integration, final demo (`v1.0`) | Planned |

---

## 18. Self-Assessment Quiz

1. **What does `colcon build` do and where must it be run?**  
   *Answer:* It compiles packages and installs executables into `install/`. It must be run from the workspace root (`~/inspection_ws`).
2. **Why is `source install/setup.bash` required?**  
   *Answer:* It adds the workspace packages and executables to the active terminal's environment paths.
3. **What is the difference between a package name, an executable name, and a node name?**  
   *Answer:* Package name is passed to `ros2 run <pkg>`; executable name is registered in `setup.py`; node name is defined inside `Node("name")` and shown in `ros2 node list`.
4. **Why does a camera require both `camera_link` and `camera_optical_frame`?**  
   *Answer:* `camera_link` uses robot body axes ($+X$ forward), whereas `camera_optical_frame` uses vision axes ($+Z$ forward, $+X$ right, $+Y$ down) needed for 3D projection.
5. **Why must RViz2's RobotModel topic use `Transient Local` durability?**  
   *Answer:* Because `robot_state_publisher` publishes `/robot_description` once as a latched message; `Transient Local` ensures late-joining subscribers still receive it.

---

## 19. Technical Glossary

- **`ament_python` / `ament_cmake`:** ROS 2 package build types for Python and C++/asset packages.
- **`colcon`:** Command-line build tool used to compile multi-package ROS 2 workspaces.
- **DDS:** Data Distribution Service middleware handling real-time node discovery and message transport.
- **QoS:** Quality of Service policies governing reliability, durability, and queue depth.
- **TF2:** ROS 2 transform library maintaining time-stamped 3D coordinate frame relationships.
- **URDF / Xacro:** XML robot modeling format and its macro-enabled preprocessor.