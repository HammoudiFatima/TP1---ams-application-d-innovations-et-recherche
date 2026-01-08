from __future__ import annotations
from dataclasses import dataclass
import math
from .utilities import AlphaFairUtility

@dataclass
class Player:
    pid: int
    a: float
    utility: AlphaFairUtility
    z: float
    arrival_time: float
    departure_time: float

    z_min: float = 0.01
    z_max: float = 1e6

    def clamp(self, z: float) -> float:
        return max(self.z_min, min(self.z_max, float(z)))

    # --- Exact allocation & derivative with respect to own z (like your notebook) ---
    @staticmethod
    def x_and_dx_dz(R: float, delta: float, z_i: float, Z_total: float) -> tuple[float, float]:
        denom = Z_total + delta
        denom = max(1e-12, denom)
        z_i = max(0.0, z_i)
        x_i = R * z_i / denom
        # exact derivative (denom depends on z_i)
        dx_dz = R * (denom - z_i) / (denom * denom)
        return x_i, dx_dz

    # --- Gradient Descent policy (actually gradient ascent on payoff) ---
    def update_GD(self, R: float, delta: float, price_lambda: float, Z_total_prev: float, eta: float) -> float:
        # Use aggregate from previous step (broadcast), as requested.
        # We approximate Z_total at update time using previous aggregate + current z_i difference
        # But to stay consistent, we use Z_total_prev + (z_i - z_i_prev) ~ Z_total_prev.
        Z_total = max(0.0, Z_total_prev)  # previous aggregate
        x_i, dx_dz = self.x_and_dx_dz(R, delta, self.z, Z_total)
        grad = self.a * self.utility.dU(x_i) * dx_dz - price_lambda
        return self.clamp(self.z + eta * grad)

    # --- Best Response ---
    def update_BR(self, R: float, delta: float, price_lambda: float, Z_total_prev: float) -> float:
        """
        Best response uses previous step aggregate communicated by owner.
        Let s_minus_i = (sum_{j!=i} z_j) + delta.
        With only broadcast sum(Z), we approximate:
          sum_{j!=i} z_j ≈ Z_total_prev - z_i_prev
        """
        Z_prev = max(0.0, Z_total_prev)
        s_minus_i = max(0.0, Z_prev - self.z) + delta
        lam = max(1e-12, float(price_lambda))

        # If alpha==1 (log utility), closed form BR:
        if abs(self.utility.alpha - 1.0) < 1e-12:
            if s_minus_i <= 1e-18:
                return self.z_min
            disc = s_minus_i * s_minus_i + 4.0 * (self.a * s_minus_i / lam)
            z_star = 0.5 * (-s_minus_i + math.sqrt(disc))
            return self.clamp(max(0.0, z_star))

        # Otherwise, do numeric best response by maximizing payoff via bisection on derivative:
        # payoff(z) = a*U(x(z)) - lam*z, x(z)=R*z/(z+s_minus_i)
        # derivative:
        # d/dz payoff = a*U'(x)*dx/dz - lam
        # with denom = z + s_minus_i, x=R*z/denom, dx/dz = R*s_minus_i/denom^2
        s = max(1e-18, s_minus_i)

        def dphi(z: float) -> float:
            z = max(0.0, float(z))
            denom = z + s
            x = R * z / denom
            dx_dz = R * s / (denom * denom)
            return self.a * self.utility.dU(x) * dx_dz - lam

        # Bracket root of dphi(z)=0 on [z_min, z_hi]
        lo = self.z_min
        hi = min(self.z_max, max(self.z_min * 10.0, 1.0))

        dlo = dphi(lo)
        dhi = dphi(hi)

        # Expand hi until derivative becomes negative (we crossed optimum) or hit z_max
        it = 0
        while dhi > 0 and hi < self.z_max and it < 60:
            hi = min(self.z_max, hi * 2.0)
            dhi = dphi(hi)
            it += 1

        # If still positive derivative at max, best is at upper bound
        if dhi > 0:
            return self.clamp(hi)

        # If already negative at lo, best is at lo
        if dlo < 0:
            return self.clamp(lo)

        # Bisection
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            dm = dphi(mid)
            if dm > 0:
                lo = mid
            else:
                hi = mid
        return self.clamp(0.5 * (lo + hi))
