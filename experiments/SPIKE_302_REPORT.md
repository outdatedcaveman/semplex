# Spike 302: do needed neurons absorb no inert weights at width 3 with four inputs? (follows Spike 292)

**Date:** 2026-12-27 · **Status:** answered (pre-registered in 5f31c29; verdicts below) · **Follows:** Spike 292 (P468), Theorem 3 (P467, machine-checked).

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

`python -m experiments.spike302 run 1` (u = 0 and 1, under 2 min each), then `analyse` → `experiments/results/spike302.json`. u = 2 was not run: it would have needed about 40 times longer, and H302.1 was already decided.

| ID | Verdict | Measured |
|---|---|---|
| H302.1 | **BROKEN** | 160 of 39,552 four-input three-neuron tasks (0.4%) have N₁ ≠ N₀, in two classes: 96 tasks 384 → 480 and 64 tasks 7,488 → 9,456 |
| H302.2 | NO VERDICT | u = 2 not run (optional) |

All other 39,392 three-neuron tasks have N₁ = N₀ exactly.

**A witness (post-hoc diagnosis, found by direct search).** f = 1633 is true exactly on {0000, 1010, 0110, 1001, 0101} (x₁x₂x₃x₄), i.e. f(x) = [x₁ + x₂ = x₃ + x₄] ∧ [Σx ≤ 3]. A network computing it for both values of y:
- n₁ = [−x₁ − x₂ − x₃ − x₄ − y ≥ −3], i.e. Σx + y ≤ 3, which carries an inert weight;
- n₂ = [x₁ + x₂ − x₃ − x₄ ≥ 0];
- n₃ = [x₁ + x₂ − x₃ − x₄ ≥ 1];
- output [n₁ + n₂ − n₃ ≥ 2] = n₁ ∧ n₂ ∧ ¬n₃.

**What it means.**
- *The conjecture "needed neurons absorb no inert weights" is false at width 3.*
- *Mechanism.* n₂ ∧ ¬n₃ confines n₁'s pivotal region to the slice x₁ + x₂ = x₃ + x₄. There Σx = 2(x₁ + x₂) takes only even values, so n₁'s pre-activation moves in steps of 2. Shifting its threshold by the inert input (3 → 2) changes nothing on the slice.
- At width 2 this cannot happen. A neuron's pivotal region is the other neuron's half-space, where the walk lemma forces steps of 1 (Theorem 3, machine-checked). At width 3 two neurons can carve out a lattice slice with a parity gap.
- *What survives.* The exponential codimension law (Theorem 6): the growth is polynomial (bounded support), so the rate log₃ N_u/u → 0 is unchanged. Exact constancy is a width-2 phenomenon, plus "most" of width 3: all of m = 3 and 99.6% of m = 4.
