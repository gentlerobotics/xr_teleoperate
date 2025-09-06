from pydantic import BaseModel, Field
from typing import Dict, Optional, List
from dataclasses import dataclass


class EefDelta(BaseModel):
    dx: float
    dy: float
    dz: float
    droll: float
    dpitch: float
    dyaw: float
    grip: float


class JointState(BaseModel):
    q: List[float]
    qd: Optional[List[float]] = None
    tau: Optional[List[float]] = None


class Observation(BaseModel):
    joint_state: Optional[JointState] = None
    eef_pose_xyz_wxyz: Optional[List[float]] = None  # [x,y,z,qw,qx,qy,qz]
    base_vel: Optional[List[float]] = None  # [vx,vy,vz,wx,wy,wz]
    gripper: Optional[float] = None


class Action(BaseModel):
    space: str = Field(default="eef_delta")  # or "joint_velocity", etc.
    eef_delta: Optional[EefDelta] = None
    joint_velocity: Optional[List[float]] = None
    gripper: Optional[float] = None


class Step(BaseModel):
    t_ns: int
    observation: Observation
    action: Action
    is_first: bool = False
    is_last: bool = False
    is_terminal: bool = False


@dataclass
class CameraSpec:
    name: str
    fps: int
    frame_size: tuple[int, int]
    codec: str = "mp4v"
