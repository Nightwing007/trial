from dataclasses import dataclass


@dataclass
class State:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0

    vx: float = 0.0
    vy: float = 0.0
    vz: float = 0.0

    yaw: float = 0.0

    armed: bool = False
