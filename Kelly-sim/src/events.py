from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Dict

class EventType(Enum):
    ARRIVAL = auto()
    DEPARTURE = auto()
    BID_ROUND = auto()
    PRICE_UPDATE = auto()
    RECORD = auto()

@dataclass(order=True)
class Event:
    time: float
    seq: int = field(compare=True)
    etype: EventType = field(compare=False)
    payload: Dict[str, Any] = field(compare=False, default_factory=dict)
