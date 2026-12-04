# Spike 133: Ceiling and ablations for the reduced mechanism

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 132 (P255: the reduced local residual-correlation model predicts trained nets at 0.943, above the circuit majority's 0.903). **Gap:** A3.

## Design

The Spike 36 tasks, saved nets and Spike 132 model are reused (same seeds).
- **Ceiling.** How well trained nets predict each other: each of the first five fitted nets of a task is scored against the majority of 5 of the remaining fitted nets (tasks with ≥ 6 fitted nets).
- **Ablations** of the reduced model:
  - `no_local`: σ′ replaced by 1, so each unit follows the *global* residual correlation;
  - `no_residual`: (y − ½) replaces (y − p), so there is no residual feedback.
- **Measure.** Agreement of each predictor's majority with fitted nets on held-out inputs.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H133.1 | The reduced mechanism is as good a predictor of a net as other trained nets are | full / ceiling ≥ 0.98 | ≤ 0.93 |
| H133.2 | Locality is necessary | full − no_local ≥ +0.02 | ≤ 0 |
| H133.3 | Residual feedback is necessary | full − no_residual ≥ +0.05 | ≤ 0 |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
