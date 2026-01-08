from __future__ import annotations
import os, sys
ROOT = os.path.dirname(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.config import SimConfig
from src.simulator import EventDrivenKellySimulator
from src.plotting import plot_trace

def main():
    cfg = SimConfig(
        policy="BR",      # "BR" or "GD"
        alpha=1.0,        # alpha-fair
        t_end=50.0,
        bid_round_dt=0.1,
        record_dt=0.1,
        enable_price_updates=False,  # start static prices
    )
    sim = EventDrivenKellySimulator(cfg)
    tr = sim.run()

    outdir = os.path.join(ROOT, "outputs_one")
    plot_trace(tr, outdir, prefix=f"{cfg.policy}_alpha{cfg.alpha}")
    print("Saved plots to", outdir)

if __name__ == "__main__":
    main()
