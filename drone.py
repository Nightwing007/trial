import asyncio
import math

from mavsdk import System
from mavsdk.offboard import (
    PositionNedYaw,
    OffboardError,
)

from state import State


class Drone:

    def __init__(self):
        self.vehicle = System()
        self.state = State()

        self.target_north = 0.0
        self.target_east = 0.0
        self.target_altitude = 0.0
        self.target_yaw = 0.0

    async def connect(self):

        await self.vehicle.connect(
            system_address="udp://:14540"
        )

        async for connection in self.vehicle.core.connection_state():
            if connection.is_connected:
                print("Connected")
                break

        asyncio.create_task(
            self._state_loop()
        )

        asyncio.create_task(
            self._offboard_loop()
        )

    async def _state_loop(self):

        async for position in self.vehicle.telemetry.position_velocity_ned():

            self.state.x = position.position.east_m
            self.state.y = position.position.north_m
            self.state.z = -position.position.down_m

            self.state.vx = position.velocity.east_m_s
            self.state.vy = position.velocity.north_m_s
            self.state.vz = -position.velocity.down_m_s

    async def arm(self):
        await self.vehicle.action.arm()

    async def takeoff(self):
        await self.vehicle.action.takeoff()

    async def land(self):
        await self.vehicle.action.land()

    async def _offboard_loop(self):

        while True:

            await self.vehicle.offboard.set_position_ned(
                PositionNedYaw(
                    self.target_north,
                    self.target_east,
                    -self.target_altitude,
                    self.target_yaw
                )
            )

            await asyncio.sleep(0.1)

    async def start_offboard(self):

        try:

            await self.vehicle.offboard.start()

            print("Offboard started")

        except OffboardError as e:

            print(f"Offboard failed: {e}")

    async def goto(
        self,
        north,
        east,
        altitude,
        yaw=0.0
    ):

        self.target_north = north
        self.target_east = east
        self.target_altitude = altitude
        self.target_yaw = yaw

    def distance_to_target(self):

        dx = self.target_east - self.state.x
        dy = self.target_north - self.state.y
        dz = self.target_altitude - self.state.z

        return math.sqrt(
            dx*dx +
            dy*dy +
            dz*dz
        )

    async def wait_until_arrived(self, tolerance=0.5):

        while True:

            distance = self.distance_to_target()

            print(
                f"Position: "
                f"N={self.state.y:.2f} "
                f"E={self.state.x:.2f} "
                f"Distance={distance:.2f}"
            )

            if distance < tolerance:
                print("Waypoint reached")
                return

            await asyncio.sleep(0.5)