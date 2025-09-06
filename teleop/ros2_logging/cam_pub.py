#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import cv2
from sensor_msgs.msg import CompressedImage, CameraInfo


class CamPub(Node):
    def __init__(self, device: int, topic_base: str, width: int = 640, height: int = 480, fps: int = 30):
        super().__init__("g1_cam_pub_" + topic_base.replace("/", "_"))
        self.pub_img = self.create_publisher(CompressedImage, f"{topic_base}/image_raw/compressed", 10)
        self.pub_info = self.create_publisher(CameraInfo, f"{topic_base}/camera_info", 10)
        self.cap = cv2.VideoCapture(device)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.cap.set(cv2.CAP_PROP_FPS, fps)
        self.timer = self.create_timer(1.0 / max(fps, 1), self.tick)
        self.width = width
        self.height = height

    def tick(self) -> None:
        ok, frame = self.cap.read()
        if not ok:
            return
        ok, buf = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
        if not ok:
            return
        now = self.get_clock().now().to_msg()

        img = CompressedImage()
        img.header.stamp = now
        img.format = "jpeg"
        img.data = buf.tobytes()
        self.pub_img.publish(img)

        info = CameraInfo()
        info.header.stamp = now
        info.width = self.width
        info.height = self.height
        # Optional intrinsics could be set here if known
        self.pub_info.publish(info)


def main() -> None:
    rclpy.init()
    nodes = [
        CamPub(0, "/g1/head"),
        # Uncomment when wrist cameras are available
        # CamPub(2, "/g1/left_wrist"),
        # CamPub(4, "/g1/right_wrist"),
    ]
    exec = rclpy.executors.MultiThreadedExecutor()
    for n in nodes:
        exec.add_node(n)
    try:
        exec.spin()
    finally:
        for n in nodes:
            n.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()


