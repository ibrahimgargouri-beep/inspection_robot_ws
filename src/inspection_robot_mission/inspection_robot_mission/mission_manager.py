#!/usr/bin/env python3
import csv
import math
import os
import time

import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
from rclpy.node import Node
from std_msgs.msg import String


class InspectionMissionManager(Node):
    def __init__(self):
        super().__init__('inspection_mission_manager')
        self.nav_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        self.latest_detection = 'NONE'
        self.sub_vision = self.create_subscription(
            String,
            '/vision/detected_station',
            self.vision_callback,
            10,
        )

        self.waypoints = [
            {'name': 'Station A', 'x': 2.6, 'y': -2.5, 'yaw': 0.0, 'expected': 'Station A (Red)'},
            {'name': 'Station B', 'x': -2.6, 'y': 2.5, 'yaw': math.pi, 'expected': 'Station B (Green)'},
            {'name': 'Station C', 'x': 0.0, 'y': 2.6, 'yaw': math.pi / 2.0, 'expected': 'Station C (Blue)'},
            {'name': 'Origin', 'x': 0.0, 'y': 0.0, 'yaw': 0.0, 'expected': 'NONE'},
        ]

    def vision_callback(self, msg: String):
        self.latest_detection = msg.data

    def make_pose(self, x: float, y: float, yaw: float) -> PoseStamped:
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.pose.position.x = float(x)
        pose.pose.position.y = float(y)
        pose.pose.position.z = 0.0
        pose.pose.orientation.x = 0.0
        pose.pose.orientation.y = 0.0
        pose.pose.orientation.z = math.sin(yaw / 2.0)
        pose.pose.orientation.w = math.cos(yaw / 2.0)
        return pose

    def send_goal_and_wait(self, wp: dict):
        goal_msg = NavigateToPose.Goal()
        goal_msg.pose = self.make_pose(wp['x'], wp['y'], wp['yaw'])

        self.get_logger().info(
            f"Navigating to {wp['name']} ({wp['x']:.2f}, {wp['y']:.2f})..."
        )
        start_time = time.time()

        send_future = self.nav_client.send_goal_async(goal_msg)
        rclpy.spin_until_future_complete(self, send_future)
        goal_handle = send_future.result()

        if not goal_handle or not goal_handle.accepted:
            self.get_logger().error(f"Goal rejected for {wp['name']}")
            return 'REJECTED', 0.0

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        elapsed = time.time() - start_time
        status_code = result_future.result().status
        status_str = 'SUCCEEDED' if status_code == 4 else f'FAILED({status_code})'
        return status_str, elapsed

    def run_mission(self):
        self.get_logger().info('Waiting for navigate_to_pose action server...')
        self.nav_client.wait_for_server()
        self.get_logger().info('Starting autonomous 3-station inspection mission!')

        records = []
        for idx, wp in enumerate(self.waypoints, start=1):
            nav_status, duration = self.send_goal_and_wait(wp)

            # Allow camera/OpenCV frames to settle for 1.5s at the station
            settle_end = time.time() + 1.5
            while time.time() < settle_end:
                rclpy.spin_once(self, timeout_sec=0.1)

            detected = self.latest_detection
            verdict = 'PASS' if (nav_status == 'SUCCEEDED' and detected == wp['expected']) else 'CHECK'

            self.get_logger().info(
                f"[{idx}/{len(self.waypoints)}] {wp['name']} | Nav: {nav_status} ({duration:.1f}s) | "
                f"Expected: {wp['expected']} | Detected: {detected} -> {verdict}"
            )
            records.append({
                'step': idx,
                'waypoint': wp['name'],
                'nav_status': nav_status,
                'duration_s': round(duration, 2),
                'expected_vision': wp['expected'],
                'detected_vision': detected,
                'verdict': verdict,
            })

        self.save_reports(records)
        self.get_logger().info('Autonomous inspection mission completed!')

    def save_reports(self, records):
        ws_dir = os.path.expanduser('~/inspection_ws')
        os.makedirs(os.path.join(ws_dir, 'results'), exist_ok=True)
        os.makedirs(os.path.join(ws_dir, 'docs'), exist_ok=True)

        csv_path = os.path.join(ws_dir, 'results', 'mission_report.csv')
        with open(csv_path, 'w', newline='') as f:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    'step',
                    'waypoint',
                    'nav_status',
                    'duration_s',
                    'expected_vision',
                    'detected_vision',
                    'verdict',
                ],
            )
            writer.writeheader()
            writer.writerows(records)

        md_path = os.path.join(ws_dir, 'docs', 'mission_day11_report.md')
        total_time = sum(r['duration_s'] for r in records)
        passed = sum(1 for r in records if r['verdict'] == 'PASS')
        with open(md_path, 'w') as f:
            f.write('# Day 11: Autonomous Navigation & Visual Inspection Mission Report\n\n')
            f.write(f'- **Overall Mission Score:** {passed}/{len(records)} checkpoints passed\n')
            f.write(f'- **Total Traversal Time:** {total_time:.2f} s\n\n')
            f.write('| Step | Waypoint | Nav Status | Duration (s) | Expected Detection | Observed Detection | Verdict |\n')
            f.write('|---|---|---|---|---|---|---|\n')
            for r in records:
                f.write(
                    f"| {r['step']} | {r['waypoint']} | `{r['nav_status']}` | "
                    f"{r['duration_s']:.2f} | {r['expected_vision']} | {r['detected_vision']} | **{r['verdict']}** |\n"
                )


def main():
    rclpy.init()
    node = InspectionMissionManager()
    try:
        node.run_mission()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
