"""
goto.py — FlyTo behavior.

Commands the drone to navigate to a target (north, east, altitude) position
using NED offboard setpoints. Blocks until the drone arrives within tolerance.
"""

from .behavior import Behavior


class FlyTo(Behavior):
    """
    Fly the drone to a specific NED position.

    The behavior sets the target position via the Drone API (which drives
    the offboard setpoint loop) and then polls until arrival.

    Args:
        drone:     Drone abstraction instance.
        north:     Target north displacement in metres from home.
        east:      Target east displacement in metres from home.
        altitude:  Target altitude in metres above home (positive = up).
        yaw:       Desired yaw angle in degrees (0 = North, default 0).
        tolerance: Arrival sphere radius in metres (default 0.5 m).
    """

    def __init__(
        self,
        drone,
        north: float,
        east: float,
        altitude: float,
        yaw: float = 0.0,
        tolerance: float = 0.5,
    ):
        self.drone = drone
        self.north = north
        self.east = east
        self.altitude = altitude
        self.yaw = yaw
        self.tolerance = tolerance

    async def execute(self) -> None:
        print(
            f"[FlyTo] → N={self.north:.1f}  E={self.east:.1f}  "
            f"Alt={self.altitude:.1f}  Yaw={self.yaw:.1f}°"
        )

        await self.drone.goto(
            self.north,
            self.east,
            self.altitude,
            self.yaw,
        )

        await self.drone.wait_until_arrived(tolerance=self.tolerance)
        print("[FlyTo] Waypoint reached.")