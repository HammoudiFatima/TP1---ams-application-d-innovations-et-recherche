from __future__ import annotations
import os, sys
ROOT = os.path.dirname(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.config import SimConfig
from src.simulator import EventDrivenKellySimulator
from src.plotting import plot_compare

def main():
    base = dict(
        seed=7,
        capacity_R=100.0,
        delta=1e-6,
        price_lambda=1.0,
        A_arrivals_per_s=0.5,
        B_departures_per_s=0.3,
        alpha=1.0,
        bid_round_dt=0.1,
        record_dt=0.1,
        t_end=50.0,
        enable_price_updates=False,  # start static
    )

    cfg_br = SimConfig(**base, policy="BR", eta=0.1)
    cfg_gd = SimConfig(**base, policy="GD", eta=0.1)

    tr_br = EventDrivenKellySimulator(cfg_br).run()
    tr_gd = EventDrivenKellySimulator(cfg_gd).run()

    outdir = os.path.join(ROOT, "outputs_compare")
    plot_compare(tr_br, "BR", tr_gd, "GD", outdir, "n_players.png", "n_players", "Active players", "#players")
    plot_compare(tr_br, "BR", tr_gd, "GD", outdir, "sum_bids.png", "sum_bids", "Sum of bids", "sum bids")
    plot_compare(tr_br, "BR", tr_gd, "GD", outdir, "welfare.png", "welfare", "Welfare", "welfare")
    plot_compare(tr_br, "BR", tr_gd, "GD", outdir, "jain.png", "jain_alloc", "Jain fairness", "Jain index")
    plot_compare(tr_br, "BR", tr_gd, "GD", outdir, "usage.png", "capacity_usage", "Capacity usage", "sum(x)/R")

    # arrivals/departures on same axes (requirement you asked)
    plot_compare(tr_br, "BR", tr_gd, "GD", outdir, "cum_arrivals.png", "cum_arrivals", "Cumulative arrivals", "cum arrivals")
    plot_compare(tr_br, "BR", tr_gd, "GD", outdir, "cum_departures.png", "cum_departures", "Cumulative departures", "cum departures")

    print("Saved comparison plots to", outdir)

if __name__ == "__main__":
    main()
