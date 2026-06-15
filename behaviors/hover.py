"""
hover.py — Hover behavior.

Keeps the drone stationary at its current position for a specified duration.
The offboard setpoint loop in the Drone class naturally holds position, so
this behavior simply waits. Includes a live countdown for situational awareness.
"""

import asyncio

from .behavior import Behavior


class Hover(Behavior):
    """
    Hold position at the current location for the given duration.

    Because the Drone offboard loop continuously re-sends the last target
    setpoint, no additional commands are required — calling this behavior
    directly after a FlyTo will keep the vehicle exactly where FlyTo left it.

    Args:
        duration: Time in seconds to hover (must be > 0).
    """

    def __init__(self, duration: float):
        if duration <= 0:
            raise ValueError(f"Hover duration must be positive, got {duration!r}")
        self.duration = duration

    async def execute(self) -> None:
        print(f"[Hover] Holding position for {self.duration:.1f} s …")

        elapsed = 0.0
        tick = 1.0  # print interval in seconds

        while elapsed < self.duration:
            remaining = self.duration - elapsed
            print(f"[Hover]   {remaining:.0f} s remaining")
            sleep_time = min(tick, remaining)
            await asyncio.sleep(sleep_time)
            elapsed += sleep_time

        print("[Hover] Done.")
