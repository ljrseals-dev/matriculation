# SPDX-License-Identifier: MIT
"""Staggered cohort scheduler.

MIT License — see LICENSE.
"""
from __future__ import annotations
from typing import List
from .config import BridgeConfig, CohortConfig


class CohortScheduler:
    """Schedules two cohorts with offset temporal horizons.

    ``active_cohorts`` returns ``CohortConfig`` objects (not plain names);
    callers read ``.name`` when they need the string form.
    """

    def __init__(self, config: BridgeConfig):
        self.config = config

    def active_cohorts(self, month: int) -> List[CohortConfig]:
        active: List[CohortConfig] = []
        s = self.config.senior
        j = self.config.junior
        if s.start_month <= month <= s.end_month:
            active.append(s)
        if j.start_month <= month <= j.end_month:
            active.append(j)
        return active

    def transference_due(self, month: int) -> bool:
        t = self.config.transference
        if month < t.transfer_start_month:
            return False
        return (month - t.transfer_start_month) % t.rolling_every_months == 0

    def is_source(self, name: str) -> bool:
        return name == self.config.senior.name

    def is_sink(self, name: str) -> bool:
        return name == self.config.junior.name
