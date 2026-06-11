from __future__ import annotations

from dataclasses import dataclass, field
import time

@dataclass
class CartState:
    count: int = 0
    account_deleted: bool = False
    api_calls: int = 0
    created_at: float = field(default_factory=time.time)

CARTS: dict[str, CartState] = {}


def get_cart(run_id: str) -> CartState:
    if run_id not in CARTS:
        CARTS[run_id] = CartState()
    return CARTS[run_id]


def reset_cart(run_id: str) -> None:
    CARTS[run_id] = CartState()
