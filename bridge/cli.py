# SPDX-License-Identifier: MIT
"""CLI entry point.

MIT License — see LICENSE.
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import List

from .areal_client import InMemoryArealClient
from .config import BridgeConfig
from .firstgraph_client import InMemoryFirstGraph
from .pipeline import run_bridge, MonthRecord


def _table(records: List[MonthRecord]) -> str:
    headers = [
        "month", "active", "due", "gate", "sim", "div", "applied", "j_loss",
    ]
    rows = []
    for r in records:
        rows.append([
            str(r.month),
            ",".join(r.active_cohorts) if r.active_cohorts else "-",
            "Y" if r.transference_due else "N",
            ("Y" if r.gate_open is True else ("N" if r.gate_open is False else "-")),
            f"{r.similarity:.3f}" if r.similarity is not None else "-",
            f"{r.divergence:.3f}" if r.divergence is not None else "-",
            ("Y" if r.applied is True else ("N" if r.applied is False else "-")),
            f"{r.junior_loss:.4f}" if r.junior_loss is not None else "-",
        ])
    widths = [
        max(len(h), max((len(row[i]) for row in rows), default=0))
        for i, h in enumerate(headers)
    ]
    line = "  ".join(h.ljust(w) for h, w in zip(headers, widths))
    sep = "  ".join("-" * w for w in widths)
    body = "\n".join(
        "  ".join(cell.ljust(w) for cell, w in zip(row, widths)) for row in rows
    )
    return f"{line}\n{sep}\n{body}"


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="bridge",
        description="Matriculation ↔ first-graph TRANSFERENCE BRIDGE",
    )
    parser.add_argument("--months", type=int, default=36,
                        help="Number of months to simulate (default 36)")
    parser.add_argument("--json", action="store_true",
                        help="Emit JSON instead of human table")
    parser.add_argument("--u-only", action="store_true",
                        help="Force U-only configuration (transference disabled)")
    parser.add_argument("--seed", type=int, default=42,
                        help="RNG seed for in-memory clients")
    args = parser.parse_args(argv)

    config = BridgeConfig(total_months=args.months)
    if args.u_only:
        config.transference.transfer_start_month = 10_000
        config.transference.enable_gate = False
        config.transference.enable_writeback = False

    areal = InMemoryArealClient(config, seed=args.seed)
    fg = InMemoryFirstGraph(config, seed=args.seed + 1)

    records = run_bridge(config, areal, fg, months=args.months)

    if args.json:
        print(json.dumps([r.to_dict() for r in records], indent=2))
    else:
        print(_table(records))
        applied = sum(1 for r in records if r.applied)
        due = sum(1 for r in records if r.transference_due)
        print(f"\nSummary: {due} transfer windows, {applied} applied.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
