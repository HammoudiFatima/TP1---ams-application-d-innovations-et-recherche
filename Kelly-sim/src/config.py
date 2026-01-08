from __future__ import annotations
from dataclasses import dataclass

@dataclass
class SimConfig:
    # Repro
    seed: int = 1

    # System
    capacity_R: float = 100.0
    delta: float = 1e-6

    # Pricing (start with static)
    price_lambda: float = 1.0

    # Arrivals / departures
    A_arrivals_per_s: float = 0.5   # intensity A
    B_departures_per_s: float = 0.3 # mean departures per second (rate)

    # Player utility parameters (alpha-fair)
    alpha: float = 1.0             # alpha=1 -> log (Kelly)
    a_min: float = 2.0
    a_max: float = 6.0

    # Bidding
    policy: str = "BR"             # "BR" or "GD"
    bid_round_dt: float = 0.1      # synchronous round period
    eta: float = 0.1               # step for GD
    z_min: float = 0.01
    z_max: float = 1e6
    z_init: float = 1.0

    # Price update events (extension)
    enable_price_updates: bool = False
    price_update_dt: float = 1.0
    price_step: float = 0.0        # start static => keep 0.0

    # Run control
    t_end: float = 50.0
    max_events: int = 500000
    record_dt: float = 0.1         # for trace logging, does NOT drive dynamics
