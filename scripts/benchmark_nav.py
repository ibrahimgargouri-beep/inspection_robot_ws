#!/usr/bin/env python3
import csv
import math
import subprocess
import time
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from nav2_msgs.action import NavigateToPose

STATIONS = [
    ("Station A", 2.6, -2.5, 0.0, 0.0, 1.0),
    ("Station B", -2.6, 2.5, 3.14159265, 1.0, 0.0),
    ("Station C", 0.0, 2.6, 1.57079633, 0.7071, 0.7071),
    ("Return", 0.0, 0.0, 0.0, 0.0, 1.0),
]

TRIALS = [STATIONS[i % 4] for i in range(10)]


def get_gazebo_pose():
    out = subprocess.check_output(
        ["gz", "model", "-m", "inspection_robot", "-p"],
        stderr=subprocess.DEVNULL,
        text=True,
    )
    lines = [l.strip() for l in out.splitlines() if l.strip().startswith("[")]
    xyz = [float(v) for v in lines[-2].strip("[]").split()]
    rpy = [float(v) for v in lines[-1].strip("[]").split()]
    return xyz[0], xyz[1], rpy[2]


class NavBenchmark(Node):
    def __init__(self):
        super().__init__("nav_benchmark")
        self._client = ActionClient(self, NavigateToPose, "navigate_to_pose")

    def send_goal(self, x, y, qz, qw):
        self._client.wait_for_server()
        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = "map"
        goal.pose.header.stamp.sec = 0
        goal.pose.header.stamp.nanosec = 0
        goal.pose.pose.position.x = float(x)
        goal.pose.pose.position.y = float(y)
        goal.pose.pose.orientation.z = float(qz)
        goal.pose.pose.orientation.w = float(qw)

        t0 = time.monotonic()
        send_future = self._client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, send_future)
        goal_handle = send_future.result()

        if not goal_handle or not goal_handle.accepted:
            return "REJECTED", time.monotonic() - t0

        res_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, res_future)
        dt = time.monotonic() - t0
        wrapped = res_future.result()
        status_code = wrapped.status
        if status_code == 4:
            return "SUCCEEDED", dt
        return f"FAILED({status_code})", dt


def main():
    rclpy.init()
    node = NavBenchmark()
    results = []

    print("=== Démarrage du benchmark Nav2 : 10 essais contrôlés ===")
    for idx, (name, xr, yr, yawr, qz, qw) in enumerate(TRIALS, start=1):
        print(f"[{idx}/10] Envoi vers {name} ({xr}, {yr})...")
        status, duration = node.send_goal(xr, yr, qz, qw)
        if status != "SUCCEEDED":
            time.sleep(1.5)
            print("   -> Nouvel essai...")
            status, duration = node.send_goal(xr, yr, qz, qw)

        time.sleep(1.5)  # Laisse la costmap et la physique se stabiliser
        x, y, yaw = get_gazebo_pose()
        pos_err_cm = round(100.0 * math.hypot(x - xr, y - yr), 1)
        yaw_err_deg = round(
            math.degrees(math.atan2(math.sin(yaw - yawr), math.cos(yaw - yawr))), 1
        )
        print(
            f"   -> {status} | Durée: {duration:.1f}s | Erreur pos: {pos_err_cm} cm | Erreur yaw: {yaw_err_deg} deg"
        )
        results.append(
            {
                "trial": idx,
                "station": name,
                "status": status,
                "duration_s": round(duration, 1),
                "pos_err_cm": pos_err_cm,
                "yaw_err_deg": yaw_err_deg,
            }
        )

    csv_path = "/home/ibrahim/inspection_ws/results/nav_10_trials.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    succeeded = [r for r in results if r["status"] == "SUCCEEDED"]
    success_rate = 100.0 * len(succeeded) / len(results)
    avg_dur = sum(r["duration_s"] for r in succeeded) / max(len(succeeded), 1)
    avg_pos = sum(r["pos_err_cm"] for r in succeeded) / max(len(succeeded), 1)
    max_pos = max((r["pos_err_cm"] for r in succeeded), default=0.0)
    avg_yaw = sum(abs(r["yaw_err_deg"]) for r in succeeded) / max(len(succeeded), 1)

    md_path = "/home/ibrahim/inspection_ws/docs/nav_day9_benchmark.md"
    with open(md_path, "w") as f:
        f.write("# Day 9: Nav2 Benchmark (10 Controlled Trials)\n\n")
        f.write(
            f"- **Success rate:** {len(succeeded)}/10 (**{success_rate:.0f}%**)\n"
        )
        f.write(f"- **Average traversal duration:** {avg_dur:.1f} s\n")
        f.write(
            f"- **Mean position error (Gazebo ground truth):** {avg_pos:.1f} cm (max: {max_pos:.1f} cm)\n"
        )
        f.write(f"- **Mean absolute yaw error:** {avg_yaw:.1f} deg\n\n")
        f.write(
            "| Trial | Target Station | Status | Duration (s) | Position Error (cm) | Yaw Error (deg) |\n"
        )
        f.write("|---|---|---|---|---|---|\n")
        for r in results:
            f.write(
                f"| {r['trial']} | {r['station']} | {r['status']} | {r['duration_s']} | {r['pos_err_cm']} | {r['yaw_err_deg']} |\n"
            )

    print(f"\nBenchmark terminé ! Taux de réussite : {success_rate:.0f}%")
    print(f"Rapport généré : {md_path}")
    rclpy.shutdown()


if __name__ == "__main__":
    main()
