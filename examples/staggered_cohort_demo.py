# SPDX-License-Identifier: MIT
"""Staggered cohort demo.

Prints active windows and transference events for a 36-month run.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bridge.config import BridgeConfig
from bridge.areal_client import InMemoryArealClient
from bridge.firstgraph_client import InMemoryFirstGraph
from bridge.pipeline import run_bridge


def main() -> None:
    config = BridgeConfig(total_months=36)
    areal = InMemoryArealClient(config, seed=42)
    fg = InMemoryFirstGraph(config, seed=43)

    print("=== Staggered Cohort Transference Demo ===")
    print(f"Senior window : months {config.senior.start_month}–{config.senior.end_month}")
    print(f"Junior window : months {config.junior.start_month}–{config.junior.end_month}")
    print(f"Transfer start: month {config.transference.transfer_start_month}")
    print(f"Rolling every : {config.transference.rolling_every_months} months")
    print()

    records = run_bridge(config, areal, fg, months=36)

    print(f"{'month':>5}  {'active':<16}  {'due':>3}  {'gate':>4}  {'sim':>6}  {'div':>6}  {'applied':>7}  {'j_loss':>7}")
    print("-" * 70)
    for r in records:
        if r.transference_due or r.month % 6 == 0:
            active = ",".join(r.active_cohorts) if r.active_cohorts else "-"
            gate = "Y" if r.gate_open is True else ("N" if r.gate_open is False else "-")
            sim = f"{r.similarity:.3f}" if r.similarity is not None else "-"
            div = f"{r.divergence:.3f}" if r.divergence is not None else "-"
            app = "Y" if r.applied is True else ("N" if r.applied is False else "-")
            loss = f"{r.junior_loss:.4f}" if r.junior_loss is not None else "-"
            print(f"{r.month:5d}  {active:<16}  {'Y' if r.transference_due else 'N':>3}  {gate:>4}  {sim:>6}  {div:>6}  {app:>7}  {loss:>7}")

    applied = sum(1 for r in records if r.applied)
    due = sum(1 for r in records if r.transference_due)
    print()
    print(f"Transfer windows: {due}  |  Applied: {applied}")


if __name__ == "__main__":
    main()
