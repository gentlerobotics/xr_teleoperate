#!/usr/bin/env bash
set -euo pipefail
ROBOT_USER=${1:-ubuntu}
ROBOT_HOST=${2:-g1.local}
REMOTE_DIR="/data/robot-logs"
LOCAL_DIR="${3:-$HOME/G1Logs}"
mkdir -p "$LOCAL_DIR"
# Copy the most recent run directory
LATEST=$(ssh ${ROBOT_USER}@${ROBOT_HOST} "ls -1 ${REMOTE_DIR} | sort | tail -n 1")
rsync -avh --progress ${ROBOT_USER}@${ROBOT_HOST}:${REMOTE_DIR}/${LATEST}/ ${LOCAL_DIR}/${LATEST}/
echo "Exported to ${LOCAL_DIR}/${LATEST}"


