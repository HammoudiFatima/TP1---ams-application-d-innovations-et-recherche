# Kelly Mechanism – Event-Driven Simulator (Arrivals/Departures, BR vs GD)

This repository contains an **event-driven simulator** for a resource allocation system based on the **Kelly mechanism**.
Multiple players bid for a shared resource, the resource owner sets a (static) linear price, and resources are allocated proportionally to bids.
Players **arrive and leave dynamically** according to exponential random processes (Poisson arrivals and exponential lifetimes).

The simulator implements:
- **Kelly allocation** with reservation term `delta`
- **Dynamic population** (arrivals / departures)
- **Repeated bidding rounds** (event-driven)
- **Two bidding revision policies**:
  - **Best Response (BR)** (closed-form for log utility and numeric BR for generic alpha-fair utility)
  - **Gradient Descent (GD)** (exact derivative of the allocation)

The output includes time-series traces and plots comparing BR vs GD on the same axes.

---

## 1. Requirements

- Python 3.10+ (3.8+ should work in most cases)
- `matplotlib`

Install dependencies:
```bash
pip install matplotlib
