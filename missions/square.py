"""
square.py — Square patrol mission (legacy example).

Flies a 5 × 5 m square at 3 m altitude with a 2 s hover at each corner.
"""

from behaviors.takeoff import Takeoff
from behaviors.goto import FlyTo
from behaviors.hover import Hover
from behaviors.land import Land
from mission_executor import MissionExecutor

ALTITUDE = 3.0


async def run(drone) -> None:
    mission = [
        Takeoff(drone, altitude=ALTITUDE),

        FlyTo(drone, north=5.0, east=0.0, altitude=ALTITUDE),
        Hover(2.0),

        FlyTo(drone, north=5.0, east=5.0, altitude=ALTITUDE),
        Hover(2.0),

        FlyTo(drone, north=0.0, east=5.0, altitude=ALTITUDE),
        Hover(2.0),

        FlyTo(drone, north=0.0, east=0.0, altitude=ALTITUDE),
        Hover(2.0),

        Land(drone),
    ]

    executor = MissionExecutor(mission)
    await executor.run()