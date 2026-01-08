from __future__ import annotations
from dataclasses import dataclass
from typing import Dict

@dataclass
class ResourceOwner:
    price_lambda: float = 1.0

    # Broadcasted aggregate from previous round (requirement)
    S_broadcast_prev: float = 0.0

    def price(self) -> float:
        return float(self.price_lambda)

    def set_price(self, new_price: float) -> None:
        if new_price < 0:
            raise ValueError("price_lambda must be >= 0")
        self.price_lambda = float(new_price)

    def broadcast_aggregate(self, bids: Dict[int, float]) -> None:
        """Called at the end of a bidding round; players use it at next round."""
        self.S_broadcast_prev = float(sum(bids.values()))
