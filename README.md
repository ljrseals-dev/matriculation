# Matriculation ↔ first-graph TRANSFERENCE BRIDGE

**MIT-licensed adapter** connecting [AReaL 2.0](https://github.com/areal-project/AReaL) (Apache-2.0) asynchronous RL services to [first-graph](https://github.com/ljrseals-dev/first-graph) (MIT) persistent dual-graph memory, with a staggered two-cohort transference schedule.

> 🔗 **RL-training bridge:** [AReaL](https://github.com/areal-project/AReaL) — asynchronous RL infrastructure for LLM agents (Apache-2.0).  
> 🔗 **Agent-side bridge:** [first-graph](https://github.com/ljrseals-dev/first-graph) — continually learning connected-graph agent / world-model (MIT).

## What it does

| Poetic term | Implementation |
|-------------|----------------|
| Training models within the 3 year with those on the second year | `CohortScheduler`: year-3 (senior) and year-2 (junior) staggered windows |
| Two classes of agentic agents | Senior / Junior cohort configs with independent namespaces |
| Learn to hear | `HearingChannel`: junior observes senior logits via inference-only call |
| And to feed on | `FeedingChannel`: gated reverse-KL distillation when the gate opens |
| The spirit of transference | `TransferenceGate`: cosine graph similarity **AND** policy divergence |
| Where learning takes place or abides | first-graph dual-graph store (retention) + AReaL train_step (transient) |

## Quick start

```bash
# Install (editable)
pip install -e ".[dev]"

# Run 36-month simulation (human table)
bridge --months 36

# JSON output
bridge --json --months 36

# U-only mode (all C flags off)
bridge --u-only --months 36

# Demo
python examples/staggered_cohort_demo.py

# Tests
pytest -q
```

## Architecture (four layers)

```
L0  Upstream (external)
    AReaL 2.0 (Apache-2.0)  ·  first-graph (MIT)

L1  Bridge interfaces (MIT)
    ArealClient  ·  FirstGraphClient  ·  in-memory refs

L2  Bridge core (MIT)
    CohortScheduler  ·  TransferenceGate  ·  HearingChannel
    FeedingChannel   ·  Pipeline  ·  CLI

L3  Potentially patentable combination (isolated)
    Cohort-age-indexed staggered windows
  + dual-signal gate (similarity ∧ divergence)
  + persistent dual-graph write-back
```

**Key rule:** L2 never hard-depends on L3 novelty. Every C component is behind a config flag or L1 interface. The U-only configuration remains MIT-distributable.

## Patent-boundary posture

- This code is **MIT**.
- Certain *combinations* are documented as **potentially patentable candidates** (class C).
- Nothing is called “patented.”
- See [PATENT_BOUNDARY.md](PATENT_BOUNDARY.md), [CLASSIFICATION.md](CLASSIFICATION.md), [PRIOR_ART.md](PRIOR_ART.md).
- Any claim drafting or §101/§103 analysis requires **attorney review**.

## License

MIT — see [LICENSE](LICENSE) and [NOTICE](NOTICE) for upstream boundaries.

AReaL remains Apache-2.0; first-graph remains MIT. This repository never copies or relicenses upstream source.
