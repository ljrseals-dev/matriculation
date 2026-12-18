# Patent-Boundary Report

**Status:** Engineering documentation. Not legal advice.  
**Date:** 2026-12-17

## What ships under MIT (U components)

All of the following are classified **U** (unpatented / prior-art / standard)
and ship freely under the MIT license of this repository:

- Two-class cohort configuration (F01)
- Generic staggered temporal windows (F02 generic portion)
- Hearing channel — read-only teacher observation (F05)
- Asynchronous service boundary usage via ArealClient (F13/F14/F15)
- Configurable dataclasses, CLI, audit records, tests, examples (F16–F22)
- In-memory reference clients and protocol-based real-service swap-in (F17, F25)
- Architectural split of persistent store vs transient optimizer (F12 U portion)

The U-only configuration (all C flags off) is covered by a passing automated
test (`test_u_only_fallback_runs`) and remains distributable under MIT even if
any C combination is later claimed, licensed, or replaced.

## What is isolated as a potentially patentable candidate (C)

The following are **combination-only candidates**. They are **not** asserted as
patented. They are isolated behind config flags and L1 interfaces:

| Component | Isolation mechanism |
|-----------|---------------------|
| Second-year checkpoint + rolling windows (F03, F04) | `enable_cohort_age_indexing` |
| Cohort-age indexing (F24) | `enable_cohort_age_indexing` |
| Dual-signal gate (similarity + divergence) (F07–F09) | `enable_gate` |
| Gated distillation / negative-transfer suppression (F06, F10) | `enable_gate` |
| Dual-graph gated write-back (F11) | `enable_writeback` |
| Staleness-aware weighting (F23) | `enable_staleness_weighting` |

When these flags are disabled, the program still runs end-to-end using only U
components (gate forced open, no write-back, wall-clock rolling schedule).

## Invention narrative (for attorney review only)

> The combination improves continual multi-agent retention by cohort-age-indexed
> staggered windows + dual-signal gate (graph-structural similarity AND policy
> divergence) + persistent dual-graph write-back, resulting in reduced negative
> transfer and reduced forgetting, solving catastrophic forgetting and policy
> staleness in asynchronous multi-agent RL.

This narrative is a drafting aid. It is **not** a claim of patentability.

## What needs attorney review

1. Any claim drafting (method, system, CRM).
2. Any §101 (Alice/Mayo) or §103 (obviousness) analysis.
3. Any formal prior-art search against USPTO / EPO / Google Patents.
4. Any assertion that a component is “patented” or “patent-pending.”
5. Freedom-to-operate analysis against existing teacher-student, curriculum,
   continual-learning, and asynchronous-RL patent families.
6. Decision whether to file, keep as trade secret, or publish defensively.

## Bridging contract (unchanged from master prompt)

- **ArealClient**: `infer`, `train_step`, `push_weights`, optional `staleness`
- **FirstGraphClient**: `embedding`, `write`
- No gradient flow through parameters from senior to junior; only gated loss
  and memory write.
- Gate decision is pure and deterministic given its four inputs.

## Upstream licensing boundaries

- AReaL remains Apache-2.0. Never copied or vendored. Called only across
  ArealClient.
- first-graph remains MIT. Called only across FirstGraphClient.
- This bridge is MIT. NOTICE states the boundary.

## Open risks

- Formal prior-art search may surface closer combinations than the high-level
  categories in PRIOR_ART.md.
- §101 risk if claims are written too abstractly (“training agents on a
  schedule”). Claims must be tied to the concrete gate, schedule, and
  write-back mechanisms with measurable technical effects.
- Enablement is strengthened by the working MIT adapter in this repository.
