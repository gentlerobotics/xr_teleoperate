#!/usr/bin/env bash
set -euo pipefail

# Usage:
#   ./scripts/deploy_to_robot.sh
# Env vars:
#   ROBOT_USER (default: unitree)
#   ROBOT_HOST (default: 192.168.5.153)
#   SSH_PASSWORD (optional; will use sshpass if set)
#   LOCAL_XR=/home/dan/GentleRobotics/xr_teleoperate
#   LOCAL_LOGGER=/home/dan/GentleRobotics/xr_teleoperate/g1-data-logger

ROBOT_USER=${ROBOT_USER:-unitree}
ROBOT_HOST=${ROBOT_HOST:-192.168.5.153}
LOCAL_XR=${LOCAL_XR:-/home/dan/GentleRobotics/xr_teleoperate}
LOCAL_LOGGER=${LOCAL_LOGGER:-/home/dan/GentleRobotics/xr_teleoperate/g1-data-logger}

remote_exec() {
  if [[ -n "${SSH_PASSWORD:-}" ]]; then
    sshpass -p "${SSH_PASSWORD}" ssh -o StrictHostKeyChecking=no "$@"
  else
    ssh "$@"
  fi
}

remote_copy_dir() {
  local SRC="$1" DST="$2"
  if [[ -n "${SSH_PASSWORD:-}" ]]; then
    sshpass -p "${SSH_PASSWORD}" rsync -avh --delete --progress \
      --exclude '.git' --exclude '__pycache__' --exclude '*.pyc' \
      -e "ssh -o StrictHostKeyChecking=no" "$SRC/" "${ROBOT_USER}@${ROBOT_HOST}:$DST/"
  else
    rsync -avh --delete --progress --exclude '.git' --exclude '__pycache__' --exclude '*.pyc' \
      "$SRC/" "${ROBOT_USER}@${ROBOT_HOST}:$DST/"
  fi
}

echo "Deploying to ${ROBOT_USER}@${ROBOT_HOST}..."

# Ensure directories
remote_exec "${ROBOT_USER}@${ROBOT_HOST}" "mkdir -p /home/${ROBOT_USER}/xr_teleoperate /home/${ROBOT_USER}/g1-data-logger"

# Sync repos
remote_copy_dir "${LOCAL_XR}" "/home/${ROBOT_USER}/xr_teleoperate"
remote_copy_dir "${LOCAL_LOGGER}" "/home/${ROBOT_USER}/g1-data-logger"

echo "Done."


