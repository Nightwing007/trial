"""
drone.py — Vehicle abstraction layer.

The Drone class is the ONLY component in this stack that talks to MAVSDK.
Everything above (behaviors, missions) calls methods on Drone and never
imports anything from the mavsdk package directly.

Responsibilities:
    - Connect to PX4 over MAVLink (UDP).
    - Run a background telemetry loop to keep State up-to-date.
    - Run a background offboard setpoint loop at 10 Hz.
    - Expose a clean, MAVSDK-agnostic API to the rest of the stack.
"""

import asyncio
import math

from mavsdk import System
from mavsdk.offboard import OffboardError, PositionNedYaw

from state import State


class Drone:
    """
    Single point of contact with the PX4 / MAVSDK vehicle.

    All MAVSDK imports and calls are confined to this class. Replacing the
    flight-controller backend only requires changes here.
    """

    # ------------------------------------------------------------------ #
    #  Construction                                                        #
    # ------------------------------------------------------------------ #

    def __init__(self, address: str = "udp://:14540"):
        self._address = address
        self.vehicle = System()
        self.state = State()

        # NED setpoint maintained by the offboard loop.
        self.target_north: float = 0.0
        self.target_east: float = 0.0
        self.target_altitude: float = 0.0   # positive = up (converted internally)
        self.target_yaw: float = 0.0

        # Track whether offboard mode is currently active.
        self._offboard_active: bool = False

    # ------------------------------------------------------------------ #
    #  Connection                                                          #
    # ------------------------------------------------------------------ #

    async def connect(self) -> None:
        """Connect to the vehicle and start background telemetry / offboard loops."""
        print(f"[Drone] Connecting to {self._address} …")
        await self.vehicle.connect(system_address=self._address)

        async for connection in self.vehicle.core.connection_state():
            if connection.is_connected:
                print("[Drone] MAVLink connection established.")
                break

        # Kick off background tasks (fire-and-forget coroutines).
        asyncio.create_task(self._state_loop(), name="drone.state_loop")
        asyncio.create_task(self._offboard_loop(), name="drone.offboard_loop")

    # ------------------------------------------------------------------ #
    #  Health / readiness                                                  #
    # ------------------------------------------------------------------ #

    async def wait_for_health(self) -> None:
        """
        Block until PX4 reports a valid global position AND home position.

        This must be awaited before arming to ensure EKF2 has converged.
        """
        print("[Drone] Waiting for position estimate …")
        async for health in self.vehicle.telemetry.health():
            if health.is_global_position_ok and health.is_home_position_ok:
                print("[Drone] Position estimate OK.")
                return

    # ------------------------------------------------------------------ #
    #  Background loops                                                    #
    # ------------------------------------------------------------------ #

    async def _state_loop(self) -> None:
        """Continuously update State from telemetry (position, velocity, armed)."""
        pos_task = asyncio.create_task(self._pos_loop())
        arm_task = asyncio.create_task(self._armed_loop())
        await asyncio.gather(pos_task, arm_task)

    async def _pos_loop(self) -> None:
        """Stream NED position-velocity into State."""
        async for pv in self.vehicle.telemetry.position_velocity_ned():
            self.state.x = pv.position.east_m
            self.state.y = pv.position.north_m
            self.state.z = -pv.position.down_m     # NED → up-positive

            self.state.vx = pv.velocity.east_m_s
            self.state.vy = pv.velocity.north_m_s
            self.state.vz = -pv.velocity.down_m_s

    async def _armed_loop(self) -> None:
        """Stream armed state into State so Land can detect disarm."""
        async for armed in self.vehicle.telemetry.armed():
            self.state.armed = armed

    async def _offboard_loop(self) -> None:
        """
        Continuously send the current target setpoint at 10 Hz.

        MAVSDK offboard mode requires a setpoint every ≤ 500 ms or PX4
        will fall back to Hold mode; 100 ms keeps plenty of margin.
        """
        while True:
            if self._offboard_active:
                await self.vehicle.offboard.set_position_ned(
                    PositionNedYaw(
                        self.target_north,
                        self.target_east,
                        -self.target_altitude,   # up-positive → NED down
                        self.target_yaw,
                    )
                )
            await asyncio.sleep(0.1)

    # ------------------------------------------------------------------ #
    #  Action API                                                          #
    # ------------------------------------------------------------------ #

    async def arm(self) -> None:
        """Arm the vehicle."""
        await self.vehicle.action.arm()
        print("[Drone] Armed.")

    async def takeoff(self) -> None:
        """
        Command a PX4 auto-takeoff (used as a fallback; prefer offboard).
        """
        await self.vehicle.action.takeoff()

    async def land(self) -> None:
        """Command PX4 to land in place."""
        await self.vehicle.action.land()

    async def start_offboard(self) -> None:
        """
        Enable PX4 offboard mode.

        PX4 requires at least one setpoint to have been sent before
        offboard can start; the offboard loop handles this automatically
        because it runs before this method is called.
        """
        try:
            # Ensure an initial setpoint is in the pipe before switching.
            await self.vehicle.offboard.set_position_ned(
                PositionNedYaw(
                    self.target_north,
                    self.target_east,
                    -self.target_altitude,
                    self.target_yaw,
                )
            )
            await self.vehicle.offboard.start()
            self._offboard_active = True
            print("[Drone] Offboard mode active.")
        except OffboardError as exc:
            print(f"[Drone] Offboard start failed: {exc}")
            raise

    async def stop_offboard(self) -> None:
        """Stop offboard mode (PX4 will fall back to Hold)."""
        try:
            await self.vehicle.offboard.stop()
            self._offboard_active = False
            print("[Drone] Offboard mode stopped.")
        except OffboardError as exc:
            # Non-fatal: offboard may already be inactive.
            print(f"[Drone] Offboard stop warning: {exc}")

    # ------------------------------------------------------------------ #
    #  Navigation API                                                      #
    # ------------------------------------------------------------------ #

    async def goto(
        self,
        north: float,
        east: float,
        altitude: float,
        yaw: float = 0.0,
    ) -> None:
        """
        Set the target position for the offboard loop.

        Args:
            north:    Metres north of home.
            east:     Metres east of home.
            altitude: Metres above home (up-positive).
            yaw:      Desired heading in degrees (0 = North).
        """
        self.target_north = north
        self.target_east = east
        self.target_altitude = altitude
        self.target_yaw = yaw

    def distance_to_target(self) -> float:
        """3-D Euclidean distance between current position and target setpoint."""
        dx = self.target_east - self.state.x
        dy = self.target_north - self.state.y
        dz = self.target_altitude - self.state.z
        return math.sqrt(dx * dx + dy * dy + dz * dz)

    async def wait_until_arrived(self, tolerance: float = 0.5) -> None:
        """
        Block until the drone is within *tolerance* metres of the target.

        Args:
            tolerance: Arrival sphere radius in metres (default 0.5 m).
        """
        while True:
            dist = self.distance_to_target()
            print(
                f"[Drone]   N={self.state.y:.2f}  E={self.state.x:.2f}  "
                f"Alt={self.state.z:.2f}  dist={dist:.2f} m"
            )
            if dist < tolerance:
                return
            await asyncio.sleep(0.5)