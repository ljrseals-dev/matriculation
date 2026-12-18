# Prior Art Hygiene

This document lists known prior-art categories relevant to the C combination
(cohort-age-indexed staggered windows + dual-signal gate + persistent dual-graph
write-back). It is maintained for freedom-to-operate hygiene and for attorney
review. It is **not** a formal prior-art search report.

## Categories (G7)

1. **Two-stage / multi-stage curricula**  
   Single-agent → multi-agent curricula; progressive complexity schedules.
   Known in MARL literature and curriculum-learning surveys.

2. **Population-based curricula / self-play**  
   Population-based training (PBT), self-play leagues, evolutionary curricula.
   OpenAI Five, AlphaStar, and related systems.

3. **Teacher-student policy distillation in MARL**  
   Classic teacher-student / mentor-mentee distillation; reverse-KL and forward-KL
   knowledge distillation applied to multi-agent policies. Read-only observation
   of a teacher policy is prior art (F05 is U).

4. **Transfer learning across tasks/domains in MARL**  
   Cross-task and cross-domain transfer; progressive neural networks; policy
   reuse. Negative-transfer awareness is discussed in the transfer-learning
   literature.

5. **Continual / lifelong learning with catastrophic-forgetting mitigation**  
   Elastic weight consolidation, progressive networks, memory replay, dual-memory
   architectures. Dual-graph or dual-store designs appear in continual-learning
   work.

6. **Asynchronous RL with stale-policy correction**  
   A3C, IMPALA, Ape-X, and more recent asynchronous actor-learner systems
   (including AReaL itself). Staleness metrics and importance-sampling corrections
   are known.

7. **Dual-graph or knowledge-graph agent memory**  
   Dual-process / dual-system cognitive architectures; knowledge-graph world
   models; analytical vs affective graph separation (first-graph’s design).
   Persistent graph memory as a retention substrate is known.

## Distinction claimed by the C combination

Most prior art discloses two-stage curricula, population-based curricula, or
teacher-student distillation **in isolation**. The alleged novelty of the C
combination is the *joint* use of:

- **(a)** cohort-age-indexed staggered temporal windows (year-3 source / year-2
  sink, second-year checkpoint + rolling windows),
- **(b)** a transference gate that is a function of **both** graph-structural
  similarity **and** policy divergence, and
- **(c)** a persistent dual-graph memory that receives the gated transfer and
  serves as the retention substrate.

No single element above is asserted as novel in isolation. The combination is
documented as a “potentially patentable candidate” only; any claim drafting or
§101/§103 analysis requires attorney review.

## Upstream systems (not prior art against the bridge, but context)

- **AReaL 2.0** (Apache-2.0) — asynchronous RL microservices for LLM agents
  (training / inference / weight-update / trajectory storage).  
  https://github.com/areal-project/AReaL

- **first-graph** (MIT) — persistent dual-graph memory (analytical + affective).  
  https://github.com/ljrseals-dev/first-graph

## Disclaimer

This file is for engineering hygiene. It is not a legal opinion, not a formal
prior-art search, and not an assertion of patentability or non-infringement.
Attorney review is required before any claim is filed or any component is
described as “patented.”
