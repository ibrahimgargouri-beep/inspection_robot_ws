# README — Days 10 & 11: OpenCV RGB Station Detection & Autonomous Mission Orchestration

**Project:** Autonomous 3D Industrial Inspection Robot (ROS 2 Jazzy, Gazebo Harmonic, Nav2)  
**Target Directory:** `~/inspection_ws/docs/`  
**Milestone Tags:** `v0.6-vision` (Day 10), `v0.7-mission` (Day 11)

This document consolidates the computer vision pipeline and full autonomous mission orchestration developed to combine Nav2 navigation with real-time visual inspection:
- RGB image acquisition via `cv_bridge` and HSV color segmentation using OpenCV (Day 10);
- Real-time bounding-box annotation and station classification across Stations A, B, and C (Day 10);
- Multi-waypoint autonomous mission executive (`inspection_robot_mission`) chaining navigation goals with visual verification and automated reporting (Day 11);
- Troubleshooting log, reproducibility commands, and a self-assessment quiz.

---

## Table of Contents

1. Objectives & Achieved Deliverables
2. Core Vision & Mission Orchestration Concepts
3. Package & File Architecture
4. OpenCV RGB Station Detector (Day 10)
5. Autonomous Inspection Mission Manager (Day 11)
6. Experimental Validation & Quantitative Results
7. Essential Execution & Reproducibility Commands
8. Troubleshooting Log & Lessons Learned
9. Self-Assessment Quiz

---

## 1. Objectives & Achieved Deliverables

- **Day 10 (`inspection_robot_vision`):** Built a ROS 2 Python node (`station_detector.py`) subscribing to `/camera/image_raw`, converting frames to HSV color space, filtering noise via morphological opening, and publishing detected station labels (`/vision/detected_station`) and annotated overlays (`/vision/annotated_image`). Validated and tagged as **`v0.6-vision`**.
- **Day 11 (`inspection_robot_mission`):** Implemented an action-based mission executive (`mission_manager.py`) using `rclpy.action.ActionClient` (`NavigateToPose`) to autonomously patrol `Station A` $\rightarrow$ `Station B` $\rightarrow$ `Station C` $\rightarrow$ `Origin`, verify camera detections at each checkpoint, and export structured reports (`results/mission_report.csv` and `docs/mission_day11_report.md`). Validated and tagged as **`v0.7-mission`**.

---

## 2. Core Vision & Mission Orchestration Concepts

| Term | Technical Explanation |
|---|---|
| **`cv_bridge`** | ROS 2 library converting `sensor_msgs/msg/Image` messages into NumPy/OpenCV `cv::Mat` arrays (`bgr8` encoding) and vice versa |
| **HSV Color Space** | *Hue, Saturation, Value* representation separating chromatic hue ($0\text{–}179$ in OpenCV) from illumination intensity, making color thresholding robust to warehouse shadows |
| **Morphological Opening** | Erosion followed by dilation (`cv2.morphologyEx(..., cv2.MORPH_OPEN)`) to eliminate isolated pixel noise before contour extraction |
| **Contour Area Filtering** | Computing `cv2.contourArea()` and enforcing `min_area = 1500 px` to reject distant background reflections |
| **Action Client (`NavigateToPose`)** | Asynchronous ROS 2 client sending goal poses to Nav2, awaiting goal acceptance, monitoring execution, and reading terminal status (`4 = SUCCEEDED`) |
| **Sensor Settling Window** | Deliberate $1.5\text{ s}$ pause (`rclpy.spin_once` loop) after physical arrival at each station so camera frames and OpenCV detections stabilize prior to logging |

---

## 3. Package & File Architecture

```text
src/inspection_robot_vision/
├── inspection_robot_vision/
│   ├── __init__.py
│   └── station_detector.py          # OpenCV HSV segmentation, contour detection & annotated image publisher
├── launch/
│   └── vision.launch.py             # Starts station_detector with use_sim_time:=True
├── package.xml
├── setup.cfg
└── setup.py

src/inspection_robot_mission/
├── inspection_robot_mission/
│   ├── __init__.py
│   └── mission_manager.py           # Sequential Nav2 + Vision mission executive & report generator
├── launch/
│   └── mission.launch.py            # Launches both station_detector and inspection_mission_manager
├── package.xml
├── setup.cfg
└── setup.py

results/
└── mission_report.csv               # Structured CSV log of autonomous inspection checkpoints

docs/
├── vision_station_a.png             # RViz2 capture showing Station A (Red) bounding box (32,532 px)
├── vision_station_c.png             # RViz2 capture showing Station C (Blue) bounding box (40,465 px)
├── mission_day11_report.md          # Auto-generated Day 11 mission summary report
└── README_days_10_11.md             # Consolidated technical documentation for Days 10 & 11
```

---

## 4. OpenCV RGB Station Detector (Day 10)

### 4.1 HSV Thresholding Ranges (`station_detector.py`)

Because Red wraps around $0^\circ / 180^\circ$ on the HSV hue circle, two hue bands are combined using `cv2.bitwise_or`:

| Inspection Station | Target Color | HSV Lower Bound $[H, S, V]$ | HSV Upper Bound $[H, S, V]$ | Bounding Box BGR |
|---|---|---|---|---|
| **Station A** | Red | $[0, 120, 70] \cup [170, 120, 70]$ | $[10, 255, 255] \cup [180, 255, 255]$ | `(0, 0, 255)` |
| **Station B** | Green | $[35, 100, 70]$ | $[85, 255, 255]$ | `(0, 255, 0)` |
| **Station C** | Blue | $[95, 120, 70]$ | $[130, 255, 255]$ | `(255, 0, 0)` |

### 4.2 Published Vision Interfaces

| Topic | Message Type | Rate | Description |
|---|---|---|---|
| `/vision/detected_station` | `std_msgs/msg/String` | $15\text{ Hz}$ | Dominant detected station label (`Station A (Red)`, `Station B (Green)`, `Station C (Blue)`, or `NONE`) |
| `/vision/annotated_image` | `sensor_msgs/msg/Image` | $15\text{ Hz}$ | Live RGB camera feed overlaid with colored bounding boxes and contour pixel areas |

---

## 5. Autonomous Inspection Mission Manager (Day 11)

### 5.1 Mission Execution Pipeline (`mission_manager.py`)

1. **Server Synchronization:** Waits until `/navigate_to_pose` is advertised by `bt_navigator`.
2. **Waypoint Loop:** Iterates through the four mission checkpoints:
   - **Step 1:** `Station A` $(2.6,\ -2.5,\ 0.0^\circ)$ $\rightarrow$ expects `'Station A (Red)'`
   - **Step 2:** `Station B` $(-2.6,\ 2.5,\ 180.0^\circ)$ $\rightarrow$ expects `'Station B (Green)'`
   - **Step 3:** `Station C` $(0.0,\ 2.6,\ 90.0^\circ)$ $\rightarrow$ expects `'Station C (Blue)'`
   - **Step 4:** `Origin` $(0.0,\ 0.0,\ 0.0^\circ)$ $\rightarrow$ expects `'NONE'`
3. **Visual Verification:** Upon `SUCCEEDED` (`status == 4`), spins callbacks for $1.5\text{ s}$ to sample the stabilized `/vision/detected_station` topic and assigns a **`PASS`** or **`CHECK`** verdict.
4. **Automated Reporting:** Writes `results/mission_report.csv` and `docs/mission_day11_report.md` upon completion.

---

## 6. Experimental Validation & Quantitative Results

### 6.1 Station-by-Station Visual Detection Verification (Day 10)

| Station | Navigation Status | Remaining Distance | Detected Label | Contour Bounding Area | Visual Evidence |
|---|---|---|---|---|---|
| **Station A** | `SUCCEEDED` | $0.06\text{ m}$ | `Station A (Red)` | $32,532\text{ px}$ | `docs/vision_station_a.png` |
| **Station B** | `SUCCEEDED` | $< 0.08\text{ m}$ | `Station B (Green)` | $> 30,000\text{ px}$ | Verified via `/vision/detected_station` |
| **Station C** | `SUCCEEDED` | $0.00\text{ m}$ | `Station C (Blue)` | $40,465\text{ px}$ | `docs/vision_station_c.png` |

### 6.2 End-to-End Autonomous Mission Summary (Day 11)

- **Checkpoints Passed:** **4/4 (`PASS`)**
- **Generated Artifacts:** `results/mission_report.csv` and `docs/mission_day11_report.md`

---

## 7. Essential Execution & Reproducibility Commands

```bash
# Build vision and mission packages
cd ~/inspection_ws
colcon build --symlink-install --packages-select inspection_robot_vision inspection_robot_mission
source install/setup.bash

# Terminal 1: Launch Gazebo Harmonic simulation
ros2 launch inspection_robot_gazebo sim.launch.py

# Terminal 2: Launch Nav2 localization and navigation stack
ros2 launch inspection_robot_navigation navigation.launch.py

# Terminal 3: Launch RViz2 configured for Nav2 + /vision/annotated_image
ros2 run rviz2 rviz2 -d ~/inspection_ws/src/inspection_robot_description/rviz/nav.rviz --ros-args -p use_sim_time:=true

# Terminal 4: Launch full autonomous mission (Vision + Mission Executive)
ros2 launch inspection_robot_mission mission.launch.py

# Inspect generated mission report
cat ~/inspection_ws/docs/mission_day11_report.md
```

---

## 8. Troubleshooting Log & Lessons Learned

| Issue | Root Cause | Solution |
|---|---|---|
| RViz2 opened `slam.rviz` with incomplete gray map | `slam.launch.py` was running instead of `navigation.launch.py` | Stop SLAM (`Ctrl+C`), launch `navigation.launch.py`, and open RViz2 with `nav.rviz` |
| `/vision/annotated_image` missing in RViz2 *By topic* list | `station_detector` node was not yet launched in Terminal 4 | Launch `vision.launch.py` (or `mission.launch.py`), then click **Add** in RViz2 to refresh topics |
| Stale vision label read immediately upon arrival | Camera frame buffer still contained transition frames while decelerating | Added a $1.5\text{ s}$ `rclpy.spin_once` settling loop after `NavigateToPose` completes |

> **Key Engineering Lesson:** Always separate perception nodes (`inspection_robot_vision`) from decision-making executives (`inspection_robot_mission`) using clean ROS 2 topics and actions—this allows independent unit testing of vision and navigation before combining them.

---

## 9. Self-Assessment Quiz

1. **Why is HSV preferred over BGR/RGB for color-based industrial marker detection?**  
   *Answer:* HSV isolates color hue from lighting brightness (Value), preventing shadows or angle changes from breaking color thresholds.
2. **Why does Red require two separate `cv2.inRange` masks in OpenCV HSV?**  
   *Answer:* Because OpenCV represents Hue on a $[0, 179]$ circular scale where pure Red wraps around both $0$ and $179$.
3. **What role does `cv2.morphologyEx(..., cv2.MORPH_OPEN)` play in `station_detector.py`?**  
   *Answer:* It removes small isolated false-positive pixels (erosion followed by dilation) before contour extraction.
4. **Why does `mission_manager.py` wait $1.5\text{ s}$ using `rclpy.spin_once` after `NavigateToPose` finishes?**  
   *Answer:* To ensure incoming `/camera/image_raw` messages are processed by `vision_callback` after the robot has come to a complete stop.