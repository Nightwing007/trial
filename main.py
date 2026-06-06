import asyncio

from drone import Drone
from missions.square import run


async def main():

    drone = Drone()

    await drone.connect()

    await run(drone)


if __name__ == "__main__":
    asyncio.run(main())