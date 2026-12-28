# Spike 318: a paired (common-random-numbers) test of atom versus density (leaps L2, L5)

**Date:** 2026-12-28 · **Status:** answered (HELD ×3) · **Follows:** Spike 315 (P496, NEITHER ×2), Proposition 13.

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

Run 2026-12-28 (`experiments/results/spike318.json`), 36 cells, 10⁵ passing draws each.

| task | mean Δ (u = 9…16) | paired s.e. | slope of Δ on ln u | predicted: density / atom-like |
|---|---|---|---|---|
| AND (w* = 1) | 0.805 | 0.038 | +0.23 | → 0.839 from below, slope 0 / slope ≈ +1 |
| XOR (w* = 2) | 1.598 | 0.010 | −0.12 | → 1.678 from below, slope 0 / slope ≈ +2 |

| ID | Verdict | Measured |
|---|---|---|
| H318.1 | **HELD** | mean Δ 0.805 (AND) and 1.598 (XOR), inside [0.55, 0.90] and [1.10, 1.80] |
| H318.2 | **HELD** | slopes +0.23 and −0.12 (bars 0.4 and 0.8; atom-like would be about +1 and +2) |
| H318.3 | **HELD** | paired s.e. 0.038 and 0.010 (bars 0.10 and 0.20) |

**Reading.**
- With the two priors compared on the same draws, the Laplace prior gains a constant 0.80 nats per needed unit per irrelevant input over the uniform prior: 96% (AND) and 95% (XOR) of the predicted log ρ_L(0)/ρ_U(0) = 0.839, approached from below as predicted. The gain does not grow with u.
- A peaked density only rescales the factorial law, while an atom at zero changes its form (Spike 309, Proposition 13). Sparsity-promoting densities such as the Laplace/L1 prior stay on the factorial side; only exact zeros give description-length scaling.
- Spike 315's NEITHER is resolved by the paired design. Individual AND increments still scatter (0.15 at u = 14, 1.36 at u = 16) but telescope to a precise mean.
