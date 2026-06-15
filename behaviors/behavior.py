"""
behavior.py — Abstract base for all drone behaviors.

Every behavior in the autonomy stack inherits from this class.
Behaviors are self-contained, reusable actions that can be composed
into missions without knowing anything about other behaviors or missions.
"""

from abc import ABC, abstractmethod


class Behavior(ABC):
    """
    Abstract base class for all drone behaviors.

    A behavior encapsulates a single, reusable drone action.
    Behaviors must never reference MAVSDK directly — they operate
    exclusively through the Drone abstraction layer.
    """

    @abstractmethod
    async def execute(self) -> None:
        """
        Execute this behavior.

        Implementations should block (await) until the behavior
        is fully complete before returning.
        """
        ...

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}>"
