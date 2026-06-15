"""
patrol.py — Perimeter patrol mission.

Flies a larger rectangle (20 × 15 m) at 4 m altitude, pausing briefly
at each corner. Useful for testing endurance / nav accuracy over longer legs.
"""

from behaviors.takeoff import Takeoff
from behaviors.goto import FlyTo
from behaviors.hover import Hover
from behaviors.land import Land
from mission_executor import MissionExecutor

ALTITUDE = 4.0


async def run(drone) -> None:
    corners = [
        (20.0,  0.0),
        (20.0, 15.0),
        ( 0.0, 15.0),
        ( 0.0,  0.0),
    ]

    mission = [Takeoff(drone, altitude=ALTITUDE)]

    for north, east in corners:
        mission.append(FlyTo(drone, north=north, east=east, altitude=ALTITUDE))
        mission.append(Hover(3.0))

    mission.append(Land(drone))

    executor = MissionExecutor(mission)
    await executor.run()
