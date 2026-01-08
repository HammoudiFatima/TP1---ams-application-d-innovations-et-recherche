from __future__ import annotations
import heapq
import random
import math
from typing import Dict, List, Optional

from .config import SimConfig
from .events import Event, EventType
from .utilities import AlphaFairUtility
from .mechanism import KellyMechanism
from .owner import ResourceOwner
from .player import Player
from .metrics import Trace

class EventDrivenKellySimulator:
    """
    Components:
      1) Players (with utility, bids)
      2) Resource owner (price + aggregated bid broadcast)
      3) Kelly mechanism (allocation)
      4) Event handler (this class + event queue)
    """

    def __init__(self, cfg: SimConfig):
        self.cfg = cfg
        self.seq = 0
        self.Q: List[Event] = []

        # Separate RNG streams (helps compare policies fairly)
        self.rng_arr = random.Random(cfg.seed + 101)
        self.rng_dep = random.Random(cfg.seed + 202)
        self.rng_player = random.Random(cfg.seed + 303)

        self.t = 0.0

        self.utility = AlphaFairUtility(alpha=cfg.alpha)
        self.mech = KellyMechanism(capacity=cfg.capacity_R, delta=cfg.delta)
        self.owner = ResourceOwner(price_lambda=cfg.price_lambda)

        self.players: Dict[int, Player] = {}
        self.next_pid = 0

        self.cum_arrivals = 0
        self.cum_departures = 0

        self.trace = Trace()

        # initial broadcast is 0
        self.owner.S_broadcast_prev = 0.0

    # ---- event queue helpers ----
    def push(self, time: float, etype: EventType, payload: dict | None = None) -> None:
        self.seq += 1
        heapq.heappush(self.Q, Event(time=time, seq=self.seq, etype=etype, payload=payload or {}))

    def exp_time(self, rng: random.Random, rate: float) -> float:
        if rate <= 0:
            return float("inf")
        u = max(1e-12, rng.random())
        return -math.log(u) / rate

    # ---- core system functions ----
    def current_bids(self) -> Dict[int, float]:
        return {pid: p.z for pid, p in self.players.items()}

    def allocate(self) -> Dict[int, float]:
        return self.mech.allocate(self.current_bids())

    def welfare(self, alloc: Dict[int, float]) -> float:
        lam = self.owner.price()
        w = 0.0
        for pid, p in self.players.items():
            x = alloc.get(pid, 0.0)
            # payoff = a*U(x) - lam*z
            w += p.a * self.utility.U(x) - lam * p.z
        return w

    # ---- event handlers ----
    def on_arrival(self) -> None:
        pid = self.next_pid
        self.next_pid += 1

        a_i = self.rng_player.uniform(self.cfg.a_min, self.cfg.a_max)
        dep_time = self.t + self.exp_time(self.rng_dep, self.cfg.B_departures_per_s)

        pl = Player(
            pid=pid,
            a=a_i,
            utility=self.utility,
            z=self.cfg.z_init,
            arrival_time=self.t,
            departure_time=dep_time,
            z_min=self.cfg.z_min,
            z_max=self.cfg.z_max,
        )
        self.players[pid] = pl
        self.cum_arrivals += 1

        # schedule departure
        self.push(dep_time, EventType.DEPARTURE, {"pid": pid})

        # schedule next arrival
        next_arrival = self.t + self.exp_time(self.rng_arr, self.cfg.A_arrivals_per_s)
        self.push(next_arrival, EventType.ARRIVAL, {})

    def on_departure(self, pid: int) -> None:
        if pid in self.players:
            del self.players[pid]
            self.cum_departures += 1

    def on_bid_round(self) -> None:
        """
        Synchronous bidding round:
        - players use aggregate from PREVIOUS step: owner.S_broadcast_prev
        - update bids simultaneously
        - owner broadcasts new aggregate for next round
        """
        if not self.players:
            # still schedule next round
            self.push(self.t + self.cfg.bid_round_dt, EventType.BID_ROUND, {})
            return

        Z_prev = self.owner.S_broadcast_prev
        lam = self.owner.price()

        # compute new bids (simultaneous)
        new_z: Dict[int, float] = {}
        for pid, p in self.players.items():
            if self.cfg.policy.upper() == "BR":
                new_z[pid] = p.update_BR(self.cfg.capacity_R, self.cfg.delta, lam, Z_prev)
            elif self.cfg.policy.upper() == "GD":
                new_z[pid] = p.update_GD(self.cfg.capacity_R, self.cfg.delta, lam, Z_prev, self.cfg.eta)
            else:
                raise ValueError(f"Unknown policy: {self.cfg.policy}")

        # commit simultaneously
        for pid, z in new_z.items():
            if pid in self.players:   # might have departed at same timestamp ordering
                self.players[pid].z = z

        # broadcast aggregate for NEXT step
        self.owner.broadcast_aggregate(self.current_bids())

        # schedule next bid round
        self.push(self.t + self.cfg.bid_round_dt, EventType.BID_ROUND, {})

    def on_price_update(self) -> None:
        # Start with static price: default price_step=0 or enable_price_updates=False.
        if self.cfg.enable_price_updates:
            new_price = max(0.0, self.owner.price_lambda + self.cfg.price_step)
            self.owner.set_price(new_price)
            self.push(self.t + self.cfg.price_update_dt, EventType.PRICE_UPDATE, {})

    def on_record(self) -> None:
        alloc = self.allocate()
        w = self.welfare(alloc)
        bids = self.current_bids()
        self.trace.record(
            t=self.t,
            bids=bids,
            alloc=alloc,
            welfare=w,
            R=self.cfg.capacity_R,
            cum_arrivals=self.cum_arrivals,
            cum_departures=self.cum_departures,
        )
        self.push(self.t + self.cfg.record_dt, EventType.RECORD, {})

    # ---- run ----
    def run(self) -> Trace:
        # initial events
        self.push(0.0, EventType.ARRIVAL, {})
        self.push(0.0, EventType.BID_ROUND, {})
        self.push(0.0, EventType.RECORD, {})
        if self.cfg.enable_price_updates:
            self.push(0.0, EventType.PRICE_UPDATE, {})

        n = 0
        while self.Q and n < self.cfg.max_events:
            ev = heapq.heappop(self.Q)
            self.t = ev.time
            if self.t > self.cfg.t_end:
                break
            n += 1

            if ev.etype == EventType.ARRIVAL:
                self.on_arrival()
            elif ev.etype == EventType.DEPARTURE:
                self.on_departure(ev.payload["pid"])
            elif ev.etype == EventType.BID_ROUND:
                self.on_bid_round()
            elif ev.etype == EventType.PRICE_UPDATE:
                self.on_price_update()
            elif ev.etype == EventType.RECORD:
                self.on_record()
            else:
                raise RuntimeError("Unknown event type")

        return self.trace
