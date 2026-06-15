"""
takeoff.py — Takeoff behavior.

Arms the drone, waits for health checks to pass, starts offboard mode,
and commands the drone to climb to the specified altitude. Blocks until
the vehicle reaches the target altitude.
"""

import asyncio

from .behavior import Behavior


class Takeoff(Behavior):
    """
    Arms the drone and climbs to the specified altitude.

    Sequence:
      1. Wait for a valid global position and home position (health check).
      2. Arm the vehicle.
      3. Start PX4 offboard mode via the Drone API.
      4. Command the initial hover setpoint at the target altitude.
      5. Block until the drone has climbed within tolerance of the altitude.

    Args:
        drone:    Drone abstraction instance.
        altitude: Target takeoff altitude in metres above home (default 3 m).
        tolerance: Arrival tolerance in metres (default 0.4 m).
    """

    def __init__(self, drone, altitude: float = 3.0, tolerance: float = 0.4):
        self.drone = drone
        self.altitude = altitude
        self.tolerance = tolerance

    async def execute(self) -> None:
        print(f"[Takeoff] Waiting for healthy position estimate …")
        await self.drone.wait_for_health()

        print(f"[Takeoff] Arming …")
        await self.drone.arm()

        # Give the autopilot a moment to process the arm command
        await asyncio.sleep(1.0)

        print(f"[Takeoff] Starting offboard mode …")
        await self.drone.start_offboard()

        # Immediately send a setpoint at takeoff altitude so offboard
        # doesn't time out before the first position command arrives.
        await self.drone.goto(0.0, 0.0, self.altitude, yaw=0.0)

        print(f"[Takeoff] Climbing to {self.altitude} m …")

        while True:
            alt = self.drone.state.z
            err = abs(self.altitude - alt)
            print(f"[Takeoff]   altitude={alt:.2f} m  err={err:.2f} m")
            if err < self.tolerance:
                print("[Takeoff] Target altitude reached.")
                return
            await asyncio.sleep(0.5)