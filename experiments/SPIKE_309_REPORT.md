# Spike 309: does an atom at zero in the weight prior switch Occam's razor from factorial to exponential? (leaps L2 + L5)

**Date:** 2026-12-27 · **Status:** pre-registered (no counted run yet) · **Follows:** Spike 300 (P481), Spike 301 (P484), `research/LEAPS.md` (L2, L5).

## Question

L2 conjectures that the razor's functional form is set by how an irrelevant input can enter a program. L5 says the uniform (continuous) prior is "super-MDL": it charges each needed unit about u·log u, against MDL's m·log u. Both predict that **giving the prior an atom at zero** (spike-and-slab: each inert weight is exactly 0 with probability q, else uniform) removes the factorial term.

A needed unit is then valid mainly when almost all its inert weights are exactly zero. That gives P ∝ q^{u·(needed units)} times a sub-factorial correction: D(u) ≈ (needed)·log q + O(√(1/u)), so the slope of D on ln u is ≈ −0.1 per needed unit. The uniform prior gives −1 per needed unit (Spikes 300–301).

## Setup

- **Estimator.** `experiments/c/spike309_is.c` (Spike 300's estimator plus a PRIOR switch). PRIOR = 1: each inert weight is 0 with probability q = 1/2, else U[−1, 1]. Proposal: atom with probability 0.9, slab U[−1, 1], exact weights. Everything else (relevant draws, exact XOR threshold restriction, Gray-code validity) as in Spike 300.
- **Tasks.** AND (1 needed unit) and XOR (2), m = 2, [2,1] real-weight threshold networks.
- **Range.** u = 8…16; two seeds (A: 309000 + 100·task + u, B: 309500 + 100·task + u); 10⁵ passing relevant draws per cell.
- **Disclosure.** Dev runs with seed 7 (AND, spike-and-slab): ln P = −8.38 (u = 4) and −13.80 (u = 12), mean D ≈ −0.68.
- **Script.** `python -m experiments.spike309 run` / `analyse` → `experiments/results/spike309.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H309.1 | No factorial term with an atom at zero | slope of D on ln u over u = 9…16: AND ≥ −0.4, XOR ≥ −0.6 | AND ≤ −0.8 or XOR ≤ −1.5 |
| H309.2 | The level is set by the atom | mean D over u = 9…16: AND in [−1.0, −0.2], XOR in [−2.0, −0.4] | AND ≤ −1.5 or XOR ≤ −3.0 |
| H309.3 | Reproducibility | seeds agree within 3 combined s.e. in ≥ 90% of cells | ≤ 70% |

**What a verdict means.**
- Held: the same networks and tasks switch from a factorial razor (uniform prior) to an exponential one (atom at zero). The razor's class is a property of the prior's support, not of the model: L2's trichotomy and L5's super-MDL claim in one experiment.

## Results

(none yet)
