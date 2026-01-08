from __future__ import annotations
import os
import matplotlib.pyplot as plt

def ensure_dir(d: str) -> None:
    os.makedirs(d, exist_ok=True)

def plot_trace(trace, outdir: str, prefix: str) -> None:
    ensure_dir(outdir)
    t = trace.times

    def save(y, title, ylabel, fname):
        plt.figure()
        plt.plot(t, y)
        plt.xlabel("time (s)")
        plt.ylabel(ylabel)
        plt.title(title)
        plt.tight_layout()
        plt.savefig(os.path.join(outdir, fname), dpi=150)
        plt.close()

    save(trace.n_players, "Active players over time", "#players", f"{prefix}_n_players.png")
    save(trace.sum_bids, "Sum of bids over time", "sum bids", f"{prefix}_sum_bids.png")
    save(trace.welfare, "Welfare over time", "welfare", f"{prefix}_welfare.png")
    save(trace.jain_alloc, "Jain fairness over time", "Jain index", f"{prefix}_jain.png")
    save(trace.capacity_usage, "Capacity usage over time", "usage (sum x / R)", f"{prefix}_usage.png")
    save(trace.cum_arrivals, "Cumulative arrivals over time", "cum arrivals", f"{prefix}_cum_arrivals.png")
    save(trace.cum_departures, "Cumulative departures over time", "cum departures", f"{prefix}_cum_departures.png")

def plot_compare(tr1, label1: str, tr2, label2: str, outdir: str, fname: str, ykey: str, title: str, ylabel: str):
    ensure_dir(outdir)
    plt.figure()
    plt.plot(tr1.times, getattr(tr1, ykey), label=label1)
    plt.plot(tr2.times, getattr(tr2, ykey), label=label2)
    plt.xlabel("time (s)")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, fname), dpi=150)
    plt.close()
