#!/usr/bin/env bash
set -e -o pipefail

# Source ROS 2 environment (Foxy preferred)
if [ -f /opt/ros/foxy/setup.bash ]; then
  source /opt/ros/foxy/setup.bash
elif [ -f /opt/ros/humble/setup.bash ]; then
  source /opt/ros/humble/setup.bash
else
  echo "ROS 2 setup.bash not found under /opt/ros/*" >&2
  exit 1
fi

OUT_BASENAME=${1:-g1_log_$(date -u +%Y-%m-%dT%H-%M-%SZ)}
# Save under teleop directory for easy discovery
OUT_DIR="$HOME/xr_teleoperate/teleop/${OUT_BASENAME}"

echo "Recording to: ${OUT_DIR} (storage: mcap)"
exec ros2 bag record \
  /g1/joint_states \
  /g1/head/image_raw/compressed /g1/head/camera_info \
  /tf /tf_static \
  # Uncomment when wrist cameras are available \
  # /g1/left_wrist/image_raw/compressed /g1/left_wrist/camera_info \
  # /g1/right_wrist/image_raw/compressed /g1/right_wrist/camera_info \
  --storage mcap -o "${OUT_DIR}"


