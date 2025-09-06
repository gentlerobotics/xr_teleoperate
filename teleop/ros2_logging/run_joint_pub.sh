#!/usr/bin/env bash
set -e -o pipefail

# Ensure ROS 2 environment and system python are used (rclpy is built for system Python)
if [ -f /opt/ros/foxy/setup.bash ]; then
  # Avoid nounset issues inside ROS 2 setup scripts
  source /opt/ros/foxy/setup.bash
elif [ -f /opt/ros/humble/setup.bash ]; then
  source /opt/ros/humble/setup.bash
else
  echo "ROS 2 setup.bash not found under /opt/ros/*" >&2
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec /usr/bin/python3 "${SCRIPT_DIR}/joint_pub.py"


