# Spike 315: does a peaked density (Laplace) prior stay factorial? The atom-versus-density dichotomy (leaps L2, L5)

**Date:** 2026-12-27 · **Status:** pre-registered (no counted run yet) · **Follows:** Spike 309 (P491), Proposition 13.

## Question

Proposition 13 says an atom at zero in the inert prior makes the razor exponential (Spike 309: slopes of D on ln u near 0). Theorem 7's argument says any prior with a bounded density near 0 keeps the factorial law (slope ≈ −1 per needed unit), however peaked the density. A Laplace prior is the standard "sparsity" prior, and it has no atom. **Prediction:** it behaves like the uniform prior, not like spike-and-slab. Sparsity-promoting densities do *not* buy MDL scaling; only exact zeros do.

## Setup

- **Estimator.** `experiments/c/spike315_is.c` (copy of Spike 309's estimator with PRIOR = 2): each inert weight ~ Laplace(0, β = 0.5) truncated to [−1, 1] (density at 0 ≈ 1.16, against 0.5 for uniform). Sampled with Spike 300's uniform adaptive proposal, reweighted by Π 2ρ(b_k). Checks before registration: with β = 10⁶ it reproduces the uniform prior's estimate exactly (u = 4, same seed), and it is identical at u = 0.
- **Tasks / range.** AND and XOR, m = 2, u = 8…16, two seeds (A: 315000 + 100·task + u, B: 315500 + 100·task + u), 10⁵ passing relevant draws per cell.
- **Script.** `python -m experiments.spike315 run` / `analyse` → `experiments/results/spike315.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H315.1 | A density prior stays factorial | slope of D on ln u over u = 9…16: AND ≤ −0.6 and XOR ≤ −1.3 | AND ≥ −0.3 or XOR ≥ −0.6 (spike-and-slab-like) |
| H315.2 | Reproducibility | seeds agree within 3 combined s.e. in ≥ 90% of cells | ≤ 70% |

**What a verdict means.**
- H315.1 held: the razor's class is set by atom versus density, so Laplace/L1-type priors are on the factorial side.
- H315.1 broken: peaked densities already give MDL-like scaling at these u, and Proposition 13's dichotomy is only asymptotic.

## Results

(none yet)
