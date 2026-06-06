from .behavior import Behavior


class FlyTo(Behavior):

    def __init__(
        self,
        drone,
        north,
        east,
        altitude,
        yaw=0.0
    ):

        self.drone = drone

        self.north = north
        self.east = east
        self.altitude = altitude
        self.yaw = yaw

    async def execute(self):

        print(
            f"FlyTo "
            f"({self.north}, "
            f"{self.east}, "
            f"{self.altitude})"
        )

        await self.drone.goto(
            self.north,
            self.east,
            self.altitude,
            self.yaw
        )

        await self.drone.wait_until_arrived()