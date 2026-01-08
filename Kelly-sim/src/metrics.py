from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List

def jain_index(values: List[float]) -> float:
    if not values:
        return 0.0
    s1 = sum(values)
    s2 = sum(v*v for v in values)
    if s2 <= 1e-18:
        return 0.0
    return (s1*s1) / (len(values) * s2)

@dataclass
class Trace:
    times: List[float] = field(default_factory=list)
    n_players: List[int] = field(default_factory=list)
    sum_bids: List[float] = field(default_factory=list)
    welfare: List[float] = field(default_factory=list)
    jain_alloc: List[float] = field(default_factory=list)
    capacity_usage: List[float] = field(default_factory=list)

    cum_arrivals: List[int] = field(default_factory=list)
    cum_departures: List[int] = field(default_factory=list)

    def record(
        self,
        t: float,
        bids: Dict[int, float],
        alloc: Dict[int, float],
        welfare: float,
        R: float,
        cum_arrivals: int,
        cum_departures: int
    ) -> None:
        self.times.append(t)
        self.n_players.append(len(bids))
        sb = sum(bids.values())
        self.sum_bids.append(sb)
        self.welfare.append(welfare)
        alloc_vals = list(alloc.values())
        self.jain_alloc.append(jain_index(alloc_vals))
        self.capacity_usage.append((sum(alloc_vals) / R) if R > 0 else 0.0)
        self.cum_arrivals.append(int(cum_arrivals))
        self.cum_departures.append(int(cum_departures))
