from __future__ import annotations
from typing import Dict

class KellyMechanism:
    def __init__(self, capacity: float, delta: float):
        if capacity <= 0:
            raise ValueError("capacity must be > 0")
        if delta < 0:
            raise ValueError("delta must be >= 0")
        self.R = float(capacity)
        self.delta = float(delta)

    def allocate(self, bids: Dict[int, float]) -> Dict[int, float]:
        clean = {i: max(0.0, float(z)) for i, z in bids.items()}
        S = sum(clean.values())
        denom = S + self.delta
        if denom <= 0:
            return {i: 0.0 for i in clean}
        return {i: self.R * clean[i] / denom for i in clean}
