# Spike 302: do needed neurons absorb no inert weights at width 3 with four inputs? (follows Spike 292)

**Date:** 2026-12-27 · **Status:** pre-registered (no run yet) · **Follows:** Spike 292 (P468), Theorem 3 (P467, machine-checked).

## Question

Theorem 3 (width 2, unit weights) says that neurons a task needs absorb no inert weights, so N_u(f) is independent of u. It is machine-checked for AND and OR outputs. At width 3 there is no proof: the walk argument breaks, because the region where a neuron is pivotal is a band of the other neurons' weighted sum, not a half-space. The only evidence is exhaustive at m = 3 (Spike 292: all 26 three-neuron tasks have constant counts for u ≤ 2). A counterexample, if one exists, is more likely with more relevant inputs. This spike extends the check to m = 4.

## Setup

- **Counter.** The frozen `experiments/c/spike292_w3.c`, unchanged, run with m = 4: [3,1] networks, hidden weights {−1, 0, 1}, hidden thresholds [−n, n + 1], output v ∈ {−1, 0, 1}³, t₀ ∈ [−3, 4].
- **Range.** u = 0 and 1 (primary). u = 2 is optional: it is run if it finishes within 3 hours, otherwise recorded as not run.
- **w*.**
  - 1: a single ±1 neuron.
  - 2: realisable by a [2,1] ±1 network at u = 0 (frozen `experiments/results/spike291_raw/A_u0.txt`).
  - 3: realisable at width 3 (non-zero count at u = 0) but not at width 2.
- **Script.** `python -m experiments.spike302 run` → `experiments/results/spike302_raw/`; `python -m experiments.spike302 analyse` → `experiments/results/spike302.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H302.1 | Generalised Theorem 3 at m = 4: every task needing three neurons has N₁ = N₀ | all such tasks | any task with N₁ ≠ N₀ |
| H302.2 | The same at u = 2 (if run) | all have N₂ = N₀ | any differs |

**What a verdict means.**
- Held: exact constancy at width 3 survives a second, larger input size, and the conjecture "needed neurons take no inert weights" stands.
- Broken: the conjecture is false at width 3, and the counterexample shows how.

## Results

(none yet)
