#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from typing import List

# TODO: Adjust names to exactly match your URDF joint names
JOINT_NAMES: List[str] = [
    # Left arm (example)
    "left_shoulder_yaw", "left_shoulder_roll", "left_shoulder_pitch",
    "left_elbow", "left_wrist_yaw",
    # Right arm (example)
    "right_shoulder_yaw", "right_shoulder_roll", "right_shoulder_pitch",
    "right_elbow", "right_wrist_yaw",
]


def read_unitree_joint_positions() -> List[float]:
    """Replace with Unitree SDK calls.

    If you want a quick integration using existing teleop code:
      - Import your controller and call get_current_motor_q() here,
        then map into the JOINT_NAMES order.
    """
    try:
        # Lazy import so this script remains importable without SDK
        from teleop.robot_control.robot_arm import G1_23_ArmController
        arm_ctrl = G1_23_ArmController(motion_mode=False, simulation_mode=False)
        q_all = arm_ctrl.get_current_motor_q().tolist()
        # TODO: Map q_all indices into JOINT_NAMES order
        # For now, take first len(JOINT_NAMES) entries
        return q_all[: len(JOINT_NAMES)]
    except Exception:
        return [0.0] * len(JOINT_NAMES)


class JointPub(Node):
    def __init__(self, hz: float = 100.0):
        super().__init__("g1_joint_pub")
        self.pub = self.create_publisher(JointState, "/g1/joint_states", 10)
        self.timer = self.create_timer(1.0 / max(hz, 1.0), self.tick)

    def tick(self) -> None:
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = JOINT_NAMES
        positions = read_unitree_joint_positions()
        msg.position = positions
        self.pub.publish(msg)


def main() -> None:
    rclpy.init()
    node = JointPub()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()


