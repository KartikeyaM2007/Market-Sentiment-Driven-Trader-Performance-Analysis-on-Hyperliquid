from __future__ import annotations
from typing import Protocol

class PlannerProvider(Protocol):
    name: str
    async def plan_next_action(self, observation: str, goal: str) -> str:
        ...
