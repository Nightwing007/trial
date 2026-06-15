"""
waypoint_hover.py — 3-waypoint transit + 25 s hover mission.

Mission profile
---------------
    Takeoff  →  WP1 (10N, 0E)  →  WP2 (10N, 10E)  →  WP3 (0N, 10E)
             →  WP4 (0N, 0E) [HOVER 25 s]  →  Land

All legs are flown at 5 m altitude.  Waypoints are expressed in metres
relative to the home position (NED frame, altitude positive-up).

Run via:
    python main.py
"""

from behaviors.takeoff import Takeoff
from behaviors.goto import FlyTo
from behaviors.hover import Hover
from behaviors.land import Land
from mission_executor import MissionExecutor

# ── Mission parameters ────────────────────────────────────────────────── #
ALTITUDE   = 5.0   # metres above home
HOVER_TIME = 25.0  # seconds to loiter at WP4
# ─────────────────────────────────────────────────────────────────────── #


async def run(drone) -> None:
    """
    Execute the 3-waypoint + 25 s hover mission.

    Args:
        drone: Connected and ready Drone instance (provided by main.py).
    """

    mission = [

        # ── Phase 1: Arm & climb to cruise altitude ──────────────────── #
        Takeoff(drone, altitude=ALTITUDE),

        # ── Phase 2: Transit through three waypoints ─────────────────── #
        FlyTo(drone, north=10.0, east=0.0,  altitude=ALTITUDE),   # WP1
        FlyTo(drone, north=10.0, east=10.0, altitude=ALTITUDE),   # WP2
        FlyTo(drone, north=0.0,  east=10.0, altitude=ALTITUDE),   # WP3

        # ── Phase 3: Arrive at WP4 and loiter for 25 s ───────────────── #
        FlyTo(drone, north=0.0,  east=0.0,  altitude=ALTITUDE),   # WP4
        Hover(HOVER_TIME),

        # ── Phase 4: Return to ground ─────────────────────────────────── #
        Land(drone),
    ]

    executor = MissionExecutor(mission)
    await executor.run()
