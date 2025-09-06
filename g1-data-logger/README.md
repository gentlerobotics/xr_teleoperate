# g1-data-logger

Standalone data logging library for Unitree G1 teleoperation sessions. Default backend uses MCAP for structured low-dimensional data plus MP4 videos per camera. Designed to be imported by `xr_teleoperate` or run as a systemd-managed service on-robot.

## Install (on robot)

```bash
python3 -m venv ~/.venvs/g1-logger && source ~/.venvs/g1-logger/bin/activate
pip install -e /home/ubuntu/g1-data-logger
```

## Quick start

```python
from g1_logger.logger import G1Logger
from g1_logger.schemas import Step, Observation, Action, EefDelta
import time

lg = G1Logger(cfg_path="/home/ubuntu/g1-data-logger/config.yaml")
now_ns = time.time_ns()
step = Step(
    t_ns=now_ns,
    observation=Observation(joint_state={"q": [0,0,0]}, eef_pose_xyz_wxyz=[0,0,0,1,0,0,0]),
    action=Action(space="eef_delta", eef_delta=EefDelta(dx=0,dy=0,dz=0,droll=0,dpitch=0,dyaw=0,grip=0)),
)
lg.log_step(step)
lg.close()
```

## Data layout

- Session directory: `/data/robot-logs/<YYYY-MM-DDTHH-MM-SSZ_run>/`
  - `session.json` (manifest)
  - `raw/lowdim.mcap` (steps, markers)
  - `videos/<cam>/<episode_id>.mp4`

## Export (stubs)

- `export_lerobot.py` and `export_rlds.py` will convert MCAP + MP4s to training-ready formats.
