from behaviors.takeoff import Takeoff
from behaviors.goto import FlyTo
from behaviors.hover import Hover
from behaviors.land import Land

from mission_executor import (
    MissionExecutor
)


async def run(drone):

    mission = [

        Takeoff(
            drone,
            altitude=2
        ),

        FlyTo(
            drone,
            5,
            0,
            2
        ),

        Hover(2),

        FlyTo(
            drone,
            5,
            5,
            2
        ),

        Hover(2),

        FlyTo(
            drone,
            0,
            5,
            2
        ),

        Hover(2),

        FlyTo(
            drone,
            0,
            0,
            2
        ),

        Land(drone)
    ]

    executor = MissionExecutor(
        mission
    )

    await executor.run()