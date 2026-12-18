# SPDX-License-Identifier: MIT
"""Configuration dataclasses.

MIT License — see LICENSE.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List


@dataclass
class CohortConfig:
    name: str
    age_years: int
    start_month: int
    end_month: int
    namespace: str

    def is_active(self, month: int) -> bool:
        return self.start_month <= month <= self.end_month


@dataclass
class TransferenceConfig:
    similarity_threshold: float = 0.55
    max_divergence: float = 0.35
    distillation_alpha: float = 0.1
    rolling_every_months: int = 3
    transfer_start_month: int = 24

    # C-component isolation flags (default True for full demo; False for U-only)
    enable_gate: bool = True
    enable_writeback: bool = True
    enable_staleness_weighting: bool = False
    enable_cohort_age_indexing: bool = True


@dataclass
class BridgeConfig:
    # Senior: 36-month run, year 3 = months 24-36.
    senior: CohortConfig = field(default_factory=lambda: CohortConfig(
        name="SENIOR", age_years=3, start_month=0, end_month=36, namespace="senior"))
    # Junior: staggered start at month 12, year 2 = months 24-36.
    # Overlap with senior's year 3 is months 24-36.
    junior: CohortConfig = field(default_factory=lambda: CohortConfig(
        name="JUNIOR", age_years=2, start_month=12, end_month=36, namespace="junior"))
    transference: TransferenceConfig = field(default_factory=TransferenceConfig)
    total_months: int = 36
    embedding_dim: int = 16
    batch_size: int = 4
    action_dim: int = 4
    state_dim: int = 8

    def cohorts(self) -> List[CohortConfig]:
        return [self.senior, self.junior]
