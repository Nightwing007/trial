"""
state.py — Vehicle state cache.

A simple dataclass updated continuously by the Drone's telemetry loop.
Behaviors read from State; they never call MAVSDK telemetry directly.

Future fields to add as the stack grows:
    yaw, pitch, roll     — attitude
    battery_pct          — battery health
    detected_objects     — from perception layer
    mission_status       — from mission layer
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class State:
    # ── Position (NED frame, altitude positive-up) ──────────────────── #
    x: float = 0.0   # east  (m)
    y: float = 0.0   # north (m)
    z: float = 0.0   # up    (m)

    # ── Velocity ─────────────────────────────────────────────────────── #
    vx: float = 0.0  # east  (m/s)
    vy: float = 0.0  # north (m/s)
    vz: float = 0.0  # up    (m/s)

    # ── Attitude ─────────────────────────────────────────────────────── #
    yaw:   float = 0.0   # degrees, 0 = North
    pitch: float = 0.0   # degrees
    roll:  float = 0.0   # degrees

    # ── Vehicle status ───────────────────────────────────────────────── #
    armed: bool = False

    # ── Perception (populated by future perception layer) ────────────── #
    detected_objects: List[str] = field(default_factory=list)
