# SPDX-License-Identifier: MIT
"""Matriculation ↔ first-graph TRANSFERENCE BRIDGE.

MIT-licensed adapter that connects AReaL 2.0 asynchronous RL services to
first-graph persistent dual-graph memory and implements a staggered
two-cohort transference schedule.
"""

from .config import BridgeConfig, CohortConfig, TransferenceConfig
from .pipeline import run_bridge, MonthRecord
from .scheduler import CohortScheduler
from .transference import TransferenceGate, HearingChannel, FeedingChannel, TransferenceResult
from .areal_client import ArealClient, InMemoryArealClient, TrainStepResult
from .firstgraph_client import FirstGraphClient, InMemoryFirstGraph

__version__ = "0.1.0"
__all__ = [
    "BridgeConfig",
    "CohortConfig",
    "TransferenceConfig",
    "run_bridge",
    "MonthRecord",
    "CohortScheduler",
    "TransferenceGate",
    "HearingChannel",
    "FeedingChannel",
    "TransferenceResult",
    "ArealClient",
    "InMemoryArealClient",
    "TrainStepResult",
    "FirstGraphClient",
    "InMemoryFirstGraph",
]
