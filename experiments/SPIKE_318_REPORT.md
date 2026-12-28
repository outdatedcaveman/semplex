# Spike 318: a paired (common-random-numbers) test of atom versus density (leaps L2, L5)

**Date:** 2026-12-28 · **Status:** pre-registered (no counted run yet) · **Follows:** Spike 315 (P496, NEITHER ×2), Proposition 13.

## Question

Spike 315 could not decide whether a peaked density prior (Laplace) is factorial like the uniform prior or exponential like spike-and-slab: independent estimates at large u are too noisy. Post hoc, its levels sat above the uniform levels by about the log density ratio at 0 per needed unit. Here the two priors are estimated **from the same draws** (common random numbers), so their difference has a small paired error.

**Prediction (density rescaling).** Under a density prior, the factorial law's ℓ₁-volume is rescaled by the density at 0. So the paired increment Δ(u) = [ln P_L(u) − ln P_U(u)] − [ln P_L(u−1) − ln P_U(u−1)] tends to w*·log(ρ_L(0)/ρ_U(0)) = w*·0.839 for β = 0.5, from below, and does **not** grow with u. An atom-like (exponential) prior would make Δ(u) grow like w*·log u (≈ +2.2 per unit at u = 9 and rising), because the uniform prior pays log u per input and the atom pays a constant.

## Setup

- **Estimator.** `experiments/c/spike318_is.c`: Spike 315's estimator. It runs the uniform prior and also accumulates, from the same draws, the Laplace (β = 0.5, truncated to [−1, 1]) estimate and the paired cross-moment. Checks before registration: both columns reproduce the separate runs of Spike 315's estimator exactly (u = 4, same seed).
- **Tasks / range.** AND (w* = 1) and XOR (w* = 2), u = 8…16, two seeds (318000 + 100·task + u and 318500 + 100·task + u), 10⁵ passing relevant draws per cell. Paired standard errors by the delta method; seeds pooled by inverse variance.
- **Script.** `python -m experiments.spike318 run` / `analyse` → `experiments/results/spike318.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H318.1 | Density rescaling level | mean Δ over u = 9…16: AND in [0.55, 0.90] and XOR in [1.10, 1.80] | AND outside [0.3, 1.2] or XOR outside [0.6, 2.4] |
| H318.2 | No log-u growth (not atom-like) | slope of Δ on ln u: AND ≤ 0.4 and XOR ≤ 0.8 | AND ≥ 0.8 or XOR ≥ 1.6 |
| H318.3 | The paired design is decisive | paired s.e. of mean Δ: AND ≤ 0.10 and XOR ≤ 0.20 | AND > 0.30 or XOR > 0.60 |

## Results

(none yet)
