# Spike 343: the razor law at new slack exponents p = 3 and 4 (the dual-norm reading)

**Date:** 2026-12-28 · **Status:** pre-registered · **Follows:** Spikes 336, 338, 339 (P518, P521, P522); Theorem 18 in `research/RAZOR_LAW.md`.

## Question

If the irrelevant inputs range over the unit ball of ℓ^q (worst case), a unit stays correct iff ‖v‖_p ≤ margin, where p = q/(q−1) is the dual exponent.
- The Boolean cube (q = ∞) gives p = 1.
- The ℓ² ball gives p = 2, exactly; Spike 339's computation is the exact worst case over the ℓ² ball.
- The ℓ^{3/2} and ℓ^{4/3} balls give p = 3 and 4.

Theorem 18 then predicts −log P_u ≍ (1/p − 1/β)·u log u (β > p), u (β = p), u^{β/p} (β < p), log u (polynomial tails):

| active prior | β | p = 3 | p = 4 |
|---|---|---|---|
| uniform | ∞ | c = ⅓ | c = ¼ |
| exp(−x⁴) | 4 | c = 1/12 ≈ 0.083 | c = 0 (MDL line) |
| Gaussian | 2 | Θ(u^{2/3}) | Θ(u^{1/2}) |
| Laplace | 1 | Θ(u^{1/3}) | Θ(u^{1/4}) |
| Cauchy | polynomial | ≈ ln 2 per doubling | ≈ 0.52 per doubling |

## Design

- One AND unit. Inert weights i.i.d. with density ∝ exp(−|v|^p), so ‖v‖_p^p ~ Gamma(u/p, 1) exactly. Accepted iff ‖v‖_p ≤ min(μ₊, μ₋).
- Quadrature: `experiments/razorquad2.py`, the six-triangle scheme of Spike 339.
  - During the checks for this spike and Spike 344, the exponential radial map ξ = e^{−τ} with the trapezoid rule was found to under-estimate P by about 2% at small u: an endpoint error at ξ = 1. It is negligible at u ≥ 32, as the earlier refinement checks showed.
  - The new library therefore uses Gauss–Legendre on ξ ∈ [0.05, 1] plus the exponential map below (`razorquad3.xi_nodes`). Frozen spikes are unchanged.
- u = 16…256; c and γ fitted on u = 32…256 as in Spike 339.

**Checks before registration** (`check`):
- Splines: errors ≤ 4·10⁻⁸.
- Monte Carlo at u = 4 (4·10⁶ draws each), z scores:

  | prior | p = 3 | p = 4 |
  |---|---|---|
  | uniform | +1.54 | +1.09 |
  | β = 4 | −0.01 | +0.09 |
  | Gaussian | +2.18 | +1.07 |
  | Laplace | +0.96 | −0.67 |
  | Cauchy | −0.27 | −0.23 |

- Refinement at u = 256: changes ≤ 3·10⁻⁸.

## Hypotheses

| ID | Hypothesis | Held if |
|---|---|---|
| H343.1 | p = 3, uniform: c = ⅓ | \|c − ⅓\| ≤ 0.03 |
| H343.2 | p = 3, β = 4: c = 1/12 | \|c − 1/12\| ≤ 0.03 |
| H343.3 | p = 3, Gaussian: γ = ⅔ | 0.57 ≤ γ ≤ 0.77 and L/u falling |
| H343.4 | p = 3, Laplace: γ = ⅓ | 0.23 ≤ γ ≤ 0.43 and L/u falling |
| H343.5 | p = 4, uniform: c = ¼ | \|c − ¼\| ≤ 0.03 |
| H343.6 | p = 4, β = 4: the MDL line | \|c\| ≤ 0.03 |
| H343.7 | p = 4, Gaussian: γ = ½ | 0.40 ≤ γ ≤ 0.60 and L/u falling |
| H343.8 | p = 4, Laplace: γ = ¼ | 0.15 ≤ γ ≤ 0.35 and L/u falling |
| H343.9 | Cauchy: Θ(log u), rate ∝ 1/p | L(256) − L(128) ∈ [0.25, 2.0]·(3/p) for p = 3 and 4 |

Each hypothesis is broken if its condition fails.
