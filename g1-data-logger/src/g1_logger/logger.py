import json
import os
import time
import cv2
import uuid
from datetime import datetime, timezone
from typing import Dict, Optional

from .schemas import Step
from .writers import McapSink
import yaml


class G1Logger:
    def __init__(self, cfg_path: str = "config.yaml"):
        with open(cfg_path) as f:
            self.cfg = yaml.safe_load(f)
        self.session_id = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")
        self.run_dir = os.path.join(self.cfg["data_root"], f"{self.session_id}_run")
        os.makedirs(self.run_dir, exist_ok=True)
        self._episode_open = False
        self._idle_s = self.cfg.get("episode_idle_split_s", 8.0)
        self._last_step_ns: Optional[int] = None

        # MCAP writer for low-dim + bookkeeping
        self._mcap = McapSink(
            os.path.join(self.run_dir, "raw", "lowdim.mcap"),
            use_zstd=self.cfg["mcap"]["use_zstd"],
            chunk_size=self.cfg["mcap"]["chunk_size_bytes"],
        )
        # Video writers per camera (created on-demand)
        self._video: Dict[str, cv2.VideoWriter] = {}
        self._video_dirs: Dict[str, str] = {}
        self._episode_idx = 0
        self._write_session_manifest()

    def _write_session_manifest(self):
        meta = {
            "session_id": self.session_id,
            "robot_model": self.cfg.get("robot_model"),
            "embodiment": self.cfg.get("embodiment"),
            "teleop_device": self.cfg.get("teleop_device"),
            "start_time_ns": int(time.time_ns()),
            "config": self.cfg,
        }
        raw_dir = os.path.join(self.run_dir, "raw")
        os.makedirs(raw_dir, exist_ok=True)
        with open(os.path.join(self.run_dir, "session.json"), "w") as f:
            json.dump(meta, f, indent=2)

    def _start_episode(self, t_ns: int):
        self._episode_open = True
        self._episode_idx += 1
        self._episode_id = f"episode_{self._episode_idx:06d}_{uuid.uuid4().hex[:8]}"
        # new video files per camera
        for cam_name, spec in (self.cfg.get("cameras") or {}).items():
            dirp = os.path.join(self.run_dir, "videos", cam_name)
            os.makedirs(dirp, exist_ok=True)
            self._video_dirs[cam_name] = dirp
            fourcc = cv2.VideoWriter_fourcc(*spec["codec"]) if spec.get("codec") else 0
            w, h = spec["frame_size"]
            fps = spec["fps"]
            vp = os.path.join(dirp, f"{self._episode_id}.mp4")
            self._video[cam_name] = cv2.VideoWriter(vp, fourcc, fps, (w, h))

        start_marker = {"episode_id": self._episode_id, "t_ns": t_ns, "is_first": True}
        self._mcap.write_json("episode_markers", t_ns, json.dumps(start_marker).encode())

    def _end_episode(self, t_ns: int, terminal: bool):
        if not self._episode_open:
            return
        # flag last in MCAP
        end_marker = {
            "episode_id": self._episode_id,
            "t_ns": t_ns,
            "is_last": True,
            "is_terminal": terminal,
        }
        self._mcap.write_json("episode_markers", t_ns, json.dumps(end_marker).encode())
        # close videos
        for vw in self._video.values():
            vw.release()
        self._video.clear()
        self._episode_open = False

    def attach_camera_frame(self, cam_name: str, frame_bgr, t_ns: Optional[int] = None):
        if cam_name not in (self._video or {}):
            return
        if t_ns is None:
            t_ns = time.time_ns()
        self._video[cam_name].write(frame_bgr)
        # also log a frame index event for alignment
        marker = {"episode_id": self._episode_id, "camera": cam_name, "t_ns": t_ns}
        self._mcap.write_json(f"camera_index/{cam_name}", t_ns, json.dumps(marker).encode())

    def log_step(self, step: Step):
        t_ns = step.t_ns
        if (self._last_step_ns is None) or ((t_ns - self._last_step_ns) > int(self._idle_s * 1e9)):
            # start new episode on idle gap
            if self._episode_open:
                self._end_episode(t_ns, terminal=False)
            self._start_episode(t_ns)
            step.is_first = True
        self._last_step_ns = t_ns
        self._mcap.write_json("steps", t_ns, step.model_dump_json().encode())

    def mark_success(self, quality_score: int = 3, notes: str = ""):
        t_ns = time.time_ns()
        meta = {
            "episode_id": self._episode_id,
            "success": True,
            "quality_score": quality_score,
            "notes": notes,
        }
        self._mcap.write_json("episode_annotations", t_ns, json.dumps(meta).encode())
        self._end_episode(t_ns, terminal=True)

    def close(self):
        if self._episode_open:
            self._end_episode(time.time_ns(), terminal=False)
        self._mcap.close()


if __name__ == "__main__":
    # Minimal CLI to initialize and close a session
    lg = G1Logger("config.yaml")
    print("Logger session:", lg.session_id, "saving under", lg.run_dir)
    lg.close()


