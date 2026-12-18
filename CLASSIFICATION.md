# Component Classification

Columns: ID | Component | Layer | Class | Rationale | Bridging exposure | FTO note

| ID  | Component                                      | Layer | Class | Rationale                                                                 | Bridging exposure                          | FTO note |
|-----|------------------------------------------------|-------|-------|---------------------------------------------------------------------------|--------------------------------------------|----------|
| F01 | Two-class agent cohorts                        | L2    | U     | Generic multi-agent cohort tagging is prior art                           | CohortConfig                               | Safe under MIT |
| F02 | Staggered temporal windows (generic)           | L2    | U     | Generic offset schedules are prior art                                    | CohortScheduler                            | Safe under MIT |
| F03 | Second-year checkpoint trigger                 | L2    | C     | Specific junior second-year checkpoint as transfer onset                  | enable_cohort_age_indexing                 | Candidate only inside combination |
| F04 | Rolling second-year windows                    | L2    | C     | Rolling every N months after checkpoint                                   | enable_cohort_age_indexing                 | Candidate only inside combination |
| F05 | Hearing channel                                | L2    | U     | Read-only teacher observation is classic teacher-student                  | HearingChannel / ArealClient.infer         | Safe under MIT |
| F06 | Feeding channel (gated distillation)           | L2    | C     | Distillation applied only when dual-signal gate opens                     | enable_gate / FeedingChannel               | Candidate only inside combination |
| F07 | Gate similarity term                           | L2    | C     | Cosine of graph embeddings as one gate input                              | TransferenceGate                           | Candidate only inside combination |
| F08 | Gate divergence term                           | L2    | C     | Mean abs diff of softmax policies as second gate input                    | TransferenceGate                           | Candidate only inside combination |
| F09 | Gate decision rule                             | L2    | C     | Open iff sim ≥ τ AND div ≤ δ                                              | enable_gate                                | Candidate only inside combination |
| F10 | Negative-transfer suppression                  | L2    | C     | No distillation when gate closed                                          | enable_gate                                | Candidate only inside combination |
| F11 | Dual-graph memory write-back                   | L2    | C     | Gated EMA write of senior emb into junior analytical graph                | enable_writeback / FirstGraphClient.write  | Candidate only inside combination |
| F12 | Persistent learning locus                      | L2    | U/C   | Architectural split (graph store vs transient optimizer) is known pattern | FirstGraphClient / ArealClient             | U core; C only in combination |
| F13 | Async service decomposition                    | L0    | U     | AReaL's contribution; prior art for our purposes                          | External                                   | AReaL Apache-2.0 |
| F14 | Weight push on applied transfer                | L2    | U     | Standard weight-publish after update                                      | ArealClient.push_weights                   | Safe under MIT |
| F15 | Trajectory/batch collection                    | L2    | U     | Standard train_step batch return                                          | ArealClient.train_step                     | Safe under MIT |
| F16 | Configurable cohorts & thresholds              | L2    | U     | Dataclass configuration                                                   | BridgeConfig                               | Safe under MIT |
| F17 | In-memory reference clients                    | L2    | U     | Deterministic test doubles                                                | InMemoryArealClient / InMemoryFirstGraph   | Safe under MIT |
| F18 | CLI                                            | L2    | U     | Standard argparse CLI                                                     | bridge.cli                                 | Safe under MIT |
| F19 | Per-month audit record                         | L2    | U     | Logging / observability                                                   | MonthRecord                                | Safe under MIT |
| F20 | Test suite                                     | L2    | U     | pytest                                                                    | tests/                                     | Safe under MIT |
| F21 | Examples                                       | L2    | U     | Demo scripts                                                              | examples/                                  | Safe under MIT |
| F22 | Licensing boundary                             | L2    | U     | MIT + NOTICE                                                              | LICENSE / NOTICE                           | Safe under MIT |
| F23 | Staleness-aware weighting                      | L2    | C     | Optional inverse-staleness weight on distillation                         | enable_staleness_weighting                 | Candidate when combined with F03–F09 |
| F24 | Cohort-age indexing                            | L2    | C     | Schedules keyed by cohort age, not wall-clock alone                       | enable_cohort_age_indexing                 | Candidate only inside combination |
| F25 | Real-service swap-in                           | L2    | U     | Protocol-based adapters                                                   | ArealClient / FirstGraphClient protocols   | Safe under MIT |

## Isolation rule

Every C component is reachable only through an L1 interface or a config flag.
With all C flags off (`enable_gate=False`, `enable_writeback=False`,
`enable_staleness_weighting=False`, `enable_cohort_age_indexing=False`) the
program still runs end-to-end. See `test_u_only_fallback_runs`.
