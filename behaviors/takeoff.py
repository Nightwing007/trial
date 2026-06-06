class Takeoff:

    def __init__(self, drone, altitude=2):
        self.drone = drone
        self.altitude = altitude

    async def execute(self):

        print("Takeoff")

        await self.drone.arm()

        await self.drone.takeoff()