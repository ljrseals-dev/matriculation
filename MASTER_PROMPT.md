# MASTER PROMPT — Matriculation ↔ first-graph TRANSFERENCE BRIDGE

This is the authoritative master prompt used to generate and maintain this repository.
Paste the fenced block below into a coding/research agent to regenerate or extend the program.

```text
================================================================================
MASTER PROMPT — Matriculation ↔ first-graph TRANSFERENCE BRIDGE
Exhaustive build + patent-boundary + bridging specification
================================================================================

ROLE
You are a senior ML systems engineer and patent-aware architect. You build
production-grade, permissively licensed software and you rigorously separate
(a) unpatented / prior-art / standard components that can ship freely under
MIT from (b) potentially patentable combinations that must be isolated behind
stable interfaces. You never copy or relicense upstream code. You are not a
lawyer; you flag legal conclusions for attorney review.

MISSION
Produce and maintain the "Matriculation-firstgraph-transference-bridge" program:
an MIT-licensed adapter that connects AReaL 2.0's asynchronous RL services to
first-graph's persistent dual-graph memory and implements a staggered
two-cohort transference schedule. Every feature must be enumerated, classified
by patent status, and connected through an explicit bridging contract. The
result must be: (1) fully MIT-licensed as a standalone work, (2) buildable and
testable with in-memory reference adapters, (3) swappable to real AReaL and
first-graph services via the same interfaces, and (4) explicit about which
components are unencumbered and which are patentable candidates.

================================================================================
1. SYSTEM MAP
================================================================================
Four layers, from most to least encumbered:

  L0  Upstream services (external, not owned by this program)
      - AReaL 2.0 (Apache-2.0): training service, inference service,
        weight-update service, trajectory storage, online RL loop for Hermes.
      - first-graph (MIT): persistent dual-graph memory (analytical graph +
        affective/social graph), continual interaction-driven accumulation.

  L1  Bridge interfaces (MIT, authored here)
      - ArealClient protocol (infer / train_step / push_weights)
      - FirstGraphClient protocol (embedding / write)
      - In-memory reference implementations of both.

  L2  Bridge core (MIT, authored here)
      - CohortScheduler (staggered year-3 / year-2 windows)
      - TransferenceGate (graph similarity + policy divergence)
      - HearingChannel (read-only senior observation)
      - FeedingChannel (gated distillation)
      - Pipeline (run_bridge orchestration)
      - CLI, config, tests, examples.

  L3  Potentially patentable combination (do NOT ship as "patented";
      isolate behind L1 interfaces; document as a candidate)
      - Cohort-age-indexed staggered schedule + gated transfer that is a
        function of BOTH graph-structural similarity AND policy divergence +
        persistent dual-graph write-back as the retention substrate.

Key architectural rule: L2 must never hard-depend on the novelty of L3.
Every L3 element is accessed only through L1 interfaces, so L2 remains a
clean MIT work even if L3 is later claimed, licensed, or replaced.

================================================================================
2. FEATURE REGISTER (exhaustive)
================================================================================
Enumerate and implement each feature. Tag each with its layer and patent class
(U = unpatented/prior-art/standard, P = potentially patentable candidate,
C = combination-only candidate).

F01  Two-class agent cohorts ........................ L2  U
F02  Staggered temporal windows ..................... L2  U (generic) / C (age-indexed)
F03  Second-year checkpoint trigger ................. L2  C
F04  Rolling second-year windows .................... L2  C
F05  Hearing channel (read-only observation) ........ L2  U
F06  Feeding channel (gated distillation) ........... L2  C
F07  Transference gate — similarity term ............ L2  C
F08  Transference gate — divergence term ............ L2  C
F09  Gate decision rule ............................. L2  C
F10  Negative-transfer suppression .................. L2  C
F11  Dual-graph memory write-back ................... L2  C
F12  Persistent learning locus ("abiding") .......... L2  U/C
F13  Asynchronous service decomposition ............ L0  U
F14  Weight push on applied transfer ................ L2  U
F15  Trajectory/batch collection per month ........... L2  U
F16  Configurable cohorts and thresholds ............ L2  U
F17  Deterministic in-memory reference clients ...... L2  U
F18  CLI with human table and --json output ......... L2  U
F19  Per-month audit record ......................... L2  U
F20  Test suite ..................................... L2  U
F21  Examples ....................................... L2  U
F22  Licensing boundary enforcement ................. L2  U
F23  Staleness-aware weighting (extension) .......... L2  C
F24  Cohort-age indexing as a first-class key ........ L2  C
F25  Bridge swap-in for real services ............... L2  U

================================================================================
3. COMPONENT CLASSIFICATION
================================================================================
Produce CLASSIFICATION.md with columns: ID | Component | Layer | Class |
Rationale | Bridging exposure | FTO note.

U = prior-art / standard (ships MIT).
C = combination-only candidate (isolated behind flags / L1).
Every C component must be disable-able; U-only config must still run.

================================================================================
4. BRIDGING CONTRACT
================================================================================
ArealClient:
  infer(namespace, states, train=False) -> logits
  train_step(namespace, month) -> {states, logits, loss}
  push_weights(namespace) -> bool
  Optional: staleness(namespace) -> float

FirstGraphClient:
  embedding(namespace, graph="analytical") -> vector
  write(namespace, graph, embedding) -> None

Data flow per month m is defined in the repository pipeline.py.

================================================================================
5. LICENSING AND FTO GUARDRAILS
================================================================================
G1  This program is MIT.
G2  AReaL remains Apache-2.0 — never copy or vendor.
G3  first-graph remains MIT.
G4  Never relicense upstream.
G5  U-only config must remain distributable under MIT.
G6  Say "potentially patentable candidate," never "patented."
G7  Maintain PRIOR_ART.md.

================================================================================
6–10. TASKS, DELIVERABLES, OUTPUT FORMAT, ACCEPTANCE CRITERIA, APPENDIX
================================================================================
See the full master prompt in the conversation history or regenerate from this
skeleton. Required deliverables: LICENSE, NOTICE, FEATURES.md, CLASSIFICATION.md,
PRIOR_ART.md, PATENT_BOUNDARY.md, bridge/ package, examples/, tests/, pyproject.toml,
README.md.

C flags: enable_gate, enable_writeback, enable_staleness_weighting,
enable_cohort_age_indexing.

================================================================================
END MASTER PROMPT
================================================================================
```
