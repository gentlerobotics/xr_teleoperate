#!/usr/bin/env bash
set -euo pipefail
MOUNT_POINT=${1:-/data}
DEVICE=${2:-/dev/nvme0n1p1}
sudo mkdir -p "$MOUNT_POINT"
sudo mount "$DEVICE" "$MOUNT_POINT"
sudo mkdir -p "$MOUNT_POINT/robot-logs"
echo "Mounted $DEVICE at $MOUNT_POINT and ensured $MOUNT_POINT/robot-logs exists."


