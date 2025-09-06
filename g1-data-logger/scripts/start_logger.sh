#!/usr/bin/env bash
set -euo pipefail
LOG_DIR="/data/robot-logs"
mkdir -p "$LOG_DIR"
python3 - <<'PY'
from g1_logger.logger import G1Logger
import time
lg = G1Logger("config.yaml")
print("Logger session:", lg.session_id, "saving under", lg.run_dir)
# This script just verifies we can open/close cleanly.
lg.close()
PY


