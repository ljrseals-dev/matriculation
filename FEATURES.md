# Feature Register

Exhaustive enumeration of features in the Matriculation ↔ first-graph TRANSFERENCE BRIDGE.
Each feature is tagged with layer (L0–L3) and patent class:

- **U** = unpatented / prior-art / standard (ships freely under MIT)
- **C** = combination-only candidate (potentially patentable only inside the specific combination; isolated behind config flags / L1 interfaces)
- **P** = potentially patentable alone (none asserted)

| ID  | Feature                                      | Layer | Class | Status |
|-----|-----------------------------------------------|-------|-------|--------|
| F01 | Two-class agent cohorts                       | L2    | U     | Implemented |
| F02 | Staggered temporal windows (generic)          | L2    | U / C | Implemented (generic U; age-indexing C) |
| F03 | Second-year checkpoint trigger                | L2    | C     | Implemented (flag: enable_cohort_age_indexing) |
| F04 | Rolling second-year windows                   | L2    | C     | Implemented |
| F05 | Hearing channel (read-only observation)       | L2    | U     | Implemented |
| F06 | Feeding channel (gated distillation)          | L2    | C     | Implemented (flag: enable_gate) |
| F07 | Transference gate — similarity term           | L2    | C     | Implemented |
| F08 | Transference gate — divergence term           | L2    | C     | Implemented |
| F09 | Gate decision rule                            | L2    | C     | Implemented |
| F10 | Negative-transfer suppression                 | L2    | C     | Implemented |
| F11 | Dual-graph memory write-back                  | L2    | C     | Implemented (flag: enable_writeback) |
| F12 | Persistent learning locus ("abiding")         | L2    | U/C   | Implemented (architectural split) |
| F13 | Asynchronous service decomposition            | L0    | U     | External (AReaL) |
| F14 | Weight push on applied transfer               | L2    | U     | Implemented |
| F15 | Trajectory/batch collection per month         | L2    | U     | Implemented |
| F16 | Configurable cohorts and thresholds           | L2    | U     | Implemented |
| F17 | Deterministic in-memory reference clients     | L2    | U     | Implemented |
| F18 | CLI with human table and --json output        | L2    | U     | Implemented |
| F19 | Per-month audit record                        | L2    | U     | Implemented |
| F20 | Test suite                                    | L2    | U     | Implemented |
| F21 | Examples                                      | L2    | U     | Implemented |
| F22 | Licensing boundary enforcement                | L2    | U     | Implemented |
| F23 | Staleness-aware weighting (extension)         | L2    | C     | Implemented (flag: enable_staleness_weighting) |
| F24 | Cohort-age indexing as a first-class key      | L2    | C     | Implemented (flag: enable_cohort_age_indexing) |
| F25 | Bridge swap-in for real services              | L2    | U     | Protocol ready; HTTP adapters optional |

## Notes

- All C components are behind config flags (`enable_gate`, `enable_writeback`, `enable_staleness_weighting`, `enable_cohort_age_indexing`) or L1 interfaces.
- Disabling all C flags yields a fully functional U-only program (see `test_u_only_fallback_runs`).
