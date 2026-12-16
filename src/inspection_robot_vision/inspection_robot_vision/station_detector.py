#!/usr/bin/env python3
import cv2
import numpy as np
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Float32, String


class StationDetector(Node):
    def __init__(self):
        super().__init__('station_detector')
        self.bridge = CvBridge()
        self.latest_depth = None

        self.sub_rgb = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, 10
        )
        self.sub_depth = self.create_subscription(
            Image, '/camera/depth/image_raw', self.depth_callback, 10
        )
        self.pub_status = self.create_publisher(String, '/vision/detected_station', 10)
        self.pub_dist = self.create_publisher(Float32, '/vision/station_distance', 10)
        self.pub_image = self.create_publisher(Image, '/vision/annotated_image', 10)

        self.min_area = 1500
        self.get_logger().info('StationDetector (RGB-D) initialized')

    def depth_callback(self, msg: Image):
        self.latest_depth = self.bridge.imgmsg_to_cv2(msg, desired_encoding='32FC1')

    def get_roi_distance(self, x: int, y: int, w: int, h: int) -> float:
        if self.latest_depth is None:
            return -1.0
        cx, cy = x + w // 2, y + h // 2
        patch = self.latest_depth[max(0, cy - 5):cy + 6, max(0, cx - 5):cx + 6]
        valid = patch[np.isfinite(patch) & (patch > 0.1) & (patch < 8.0)]
        return float(np.median(valid)) if valid.size > 0 else -1.0

    def image_callback(self, msg: Image):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        red_mask1 = cv2.inRange(hsv, np.array([0, 120, 70]), np.array([10, 255, 255]))
        red_mask2 = cv2.inRange(hsv, np.array([170, 120, 70]), np.array([180, 255, 255]))
        masks = {
            'Station A (Red)': (cv2.bitwise_or(red_mask1, red_mask2), (0, 0, 255)),
            'Station B (Green)': (
                cv2.inRange(hsv, np.array([35, 100, 70]), np.array([85, 255, 255])),
                (0, 255, 0),
            ),
            'Station C (Blue)': (
                cv2.inRange(hsv, np.array([95, 120, 70]), np.array([130, 255, 255])),
                (255, 0, 0),
            ),
        }

        detected_label = 'NONE'
        detected_dist = -1.0
        best_area = 0
        kernel = np.ones((5, 5), np.uint8)

        for label, (mask, bgr_color) in masks.items():
            clean_mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            contours, _ = cv2.findContours(
                clean_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )
            for cnt in contours:
                area = cv2.contourArea(cnt)
                if area > self.min_area:
                    x, y, w, h = cv2.boundingRect(cnt)
                    dist_m = self.get_roi_distance(x, y, w, h)
                    dist_txt = f' | {dist_m:.2f}m' if dist_m > 0 else ''
                    cv2.rectangle(frame, (x, y), (x + w, y + h), bgr_color, 3)
                    cv2.putText(
                        frame,
                        f'{label}{dist_txt}',
                        (x, max(y - 10, 20)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        bgr_color,
                        2,
                    )
                    if area > best_area:
                        best_area = area
                        detected_label = label
                        detected_dist = dist_m

        status_msg = String()
        status_msg.data = detected_label
        self.pub_status.publish(status_msg)

        dist_msg = Float32()
        dist_msg.data = detected_dist
        self.pub_dist.publish(dist_msg)

        out_img = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        out_img.header = msg.header
        self.pub_image.publish(out_img)


def main():
    rclpy.init()
    node = StationDetector()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
