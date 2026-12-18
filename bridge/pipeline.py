# SPDX-License-Identifier: MIT
"""End-to-end transference pipeline.

MIT License — see LICENSE.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import List, Optional, Dict, Any

from .config import BridgeConfig
from .scheduler import CohortScheduler
from .transference import TransferenceGate, HearingChannel, FeedingChannel


@dataclass
class MonthRecord:
    month: int
    active_cohorts: List[str]
    transference_due: bool
    gate_open: Optional[bool] = None
    similarity: Optional[float] = None
    divergence: Optional[float] = None
    applied: Optional[bool] = None
    junior_loss: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def run_bridge(config: BridgeConfig,
               areal_client,
               firstgraph_client,
               months: Optional[int] = None) -> List[MonthRecord]:
    scheduler = CohortScheduler(config)
    gate = TransferenceGate(config.transference)
    hearing = HearingChannel(areal_client, firstgraph_client)
    feeding = FeedingChannel(
        gate, config.transference,
        areal_client=areal_client,
        firstgraph_client=firstgraph_client,
    )

    senior_ns = config.senior.namespace
    junior_ns = config.junior.namespace
    senior_name = config.senior.name
    junior_name = config.junior.name

    total = config.total_months if months is None else months
    history: List[MonthRecord] = []

    for month in range(total + 1):
        active = scheduler.active_cohorts(month)
        active_names = [c.name for c in active]
        due = scheduler.transference_due(month)
        rec = MonthRecord(month=month, active_cohorts=active_names, transference_due=due)

        if due and senior_name in active_names and junior_name in active_names:
            junior_batch = areal_client.train_step(junior_ns, month)
            obs = hearing.observe(senior_ns, junior_batch["states"])
            senior_batch = {
                "logits": obs["logits"],
                "graph_emb": obs["graph_emb"],
            }
            junior_emb = firstgraph_client.embedding(junior_ns)
            result = feeding.apply(
                senior_batch, junior_batch, junior_emb,
                junior_namespace=junior_ns,
            )

            rec.gate_open = result.gate_open
            rec.similarity = result.similarity
            rec.divergence = result.divergence
            rec.applied = result.applied
            rec.junior_loss = result.loss

        history.append(rec)

    return history
