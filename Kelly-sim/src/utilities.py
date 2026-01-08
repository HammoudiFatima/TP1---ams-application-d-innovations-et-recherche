from __future__ import annotations
import math
from dataclasses import dataclass

@dataclass
class AlphaFairUtility:
    alpha: float = 1.0
    eps: float = 1e-10

    def U(self, x: float) -> float:
        x = max(self.eps, float(x))
        a = float(self.alpha)
        if abs(a - 1.0) < 1e-12:
            return math.log(x)
        return (x ** (1.0 - a) - 1.0) / (1.0 - a)

    def dU(self, x: float) -> float:
        x = max(self.eps, float(x))
        a = float(self.alpha)
        if abs(a - 1.0) < 1e-12:
            return 1.0 / x
        return x ** (-a)
