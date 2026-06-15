"""
land.py — Land behavior.

Disengages offboard mode and commands the drone to land via the PX4
action API. Blocks until the vehicle is disarmed (on the ground).
"""

import asyncio

from .behavior import Behavior


class Land(Behavior):
    """
    Command the drone to land and wait until it is on the ground.

    Sequence:
      1. Stop offboard mode (so PX4's built-in land mode can take over).
      2. Issue the land command via the Drone API.
      3. Poll the armed state; return once the vehicle disarms itself,
         which PX4 does automatically after touchdown.

    Args:
        drone: Drone abstraction instance.
    """

    def __init__(self, drone):
        self.drone = drone

    async def execute(self) -> None:
        print("[Land] Stopping offboard and landing …")
        await self.drone.stop_offboard()
        await self.drone.land()

        print("[Land] Waiting for disarm …")
        while True:
            if not self.drone.state.armed:
                print("[Land] Vehicle disarmed — mission complete.")
                return
            print("[Land]   still airborne …")
            await asyncio.sleep(1.0)
