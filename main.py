"""
main.py — Entry point for the autonomous drone stack.

Connects to PX4 SITL (Gazebo Harmonic) over UDP and runs the selected
mission.  To switch missions, change the import below.

Usage:
    # 1. Launch PX4 SITL + Gazebo:
    #    cd <px4-autopilot>
    #    make px4_sitl gz_x500
    #
    # 2. In a separate terminal, run this script:
    #    python main.py
"""

import asyncio

from drone import Drone
from missions.waypoint_hover import run   # ← active mission


async def main() -> None:
    drone = Drone()
    await drone.connect()
    await run(drone)


if __name__ == "__main__":
    asyncio.run(main())