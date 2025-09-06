#!/usr/bin/env python3
import math
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy, HistoryPolicy
from geometry_msgs.msg import TransformStamped
from tf2_msgs.msg import TFMessage


def rpy_to_quat(roll: float, pitch: float, yaw: float):
    cr = math.cos(roll * 0.5)
    sr = math.sin(roll * 0.5)
    cp = math.cos(pitch * 0.5)
    sp = math.sin(pitch * 0.5)
    cy = math.cos(yaw * 0.5)
    sy = math.sin(yaw * 0.5)
    qw = cr * cp * cy + sr * sp * sy
    qx = sr * cp * cy - cr * sp * sy
    qy = cr * sp * cy + sr * cp * sy
    qz = cr * cp * sy - sr * sp * cy
    return (qx, qy, qz, qw)


class StaticTFPublisher(Node):
    def __init__(self):
        super().__init__("g1_static_tf_pub")
        qos = QoSProfile(
            depth=1,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
        )
        self.pub_static = self.create_publisher(TFMessage, "/tf_static", qos)
        # Also publish to /tf at low rate so tools that don't latch see it
        self.pub_tf = self.create_publisher(TFMessage, "/tf", 10)

        # Define static transforms (edit as needed)
        # base_link -> head_cam_optical
        self.head_t = self._make_tf(
            parent="base_link",
            child="head_cam_optical",
            x=0.0,
            y=0.0,
            z=0.0,
            roll=0.0,
            pitch=0.0,
            yaw=0.0,
        )

        # TODO: add wrist cameras when available
        # self.left_wrist_t = self._make_tf("base_link", "left_wrist_cam_optical", ...)
        # self.right_wrist_t = self._make_tf("base_link", "right_wrist_cam_optical", ...)

        # Publish once on /tf_static
        self._publish_static()
        # Periodic re-publish on /tf for visualization convenience
        self.create_timer(1.0, self._publish_tf)

    def _make_tf(self, parent: str, child: str, x: float, y: float, z: float, roll: float, pitch: float, yaw: float) -> TransformStamped:
        msg = TransformStamped()
        msg.header.frame_id = parent
        msg.child_frame_id = child
        qx, qy, qz, qw = rpy_to_quat(roll, pitch, yaw)
        msg.transform.translation.x = float(x)
        msg.transform.translation.y = float(y)
        msg.transform.translation.z = float(z)
        msg.transform.rotation.x = qx
        msg.transform.rotation.y = qy
        msg.transform.rotation.z = qz
        msg.transform.rotation.w = qw
        return msg

    def _stamp(self, t: TransformStamped):
        t.header.stamp = self.get_clock().now().to_msg()
        return t

    def _publish_static(self):
        msg = TFMessage(transforms=[self._stamp(self.head_t)])
        self.pub_static.publish(msg)

    def _publish_tf(self):
        msg = TFMessage(transforms=[self._stamp(self.head_t)])
        self.pub_tf.publish(msg)


def main():
    rclpy.init()
    node = StaticTFPublisher()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()


