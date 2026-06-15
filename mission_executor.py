"""
mission_executor.py — Sequential mission runner.

The MissionExecutor takes an ordered list of Behavior objects and runs
them one-by-one. It is the only component that knows about the ordering;
missions just declare what behaviors they need.
"""

import asyncio
from typing import List

from behaviors.behavior import Behavior


class MissionExecutor:
    """
    Runs a list of behaviors sequentially.

    Each behavior's ``execute()`` coroutine is awaited to completion
    before the next one begins. A failed behavior (exception) aborts
    the remaining mission and re-raises.

    Args:
        behaviors: Ordered list of Behavior instances to execute.
    """

    def __init__(self, behaviors: List[Behavior]):
        self.behaviors = behaviors

    async def run(self) -> None:
        total = len(self.behaviors)
        print(f"\n{'='*50}")
        print(f"[Mission] Starting — {total} behavior(s)")
        print(f"{'='*50}\n")

        for idx, behavior in enumerate(self.behaviors, start=1):
            print(f"[Mission] Step {idx}/{total}: {behavior!r}")
            try:
                await behavior.execute()
            except Exception as exc:
                print(
                    f"[Mission] !! Behavior {behavior!r} raised an error: {exc}"
                )
                raise

        print(f"\n{'='*50}")
        print("[Mission] All steps complete.")
        print(f"{'='*50}\n")
