# Spike 343: the razor law at new slack exponents p = 3 and 4 (the dual-norm reading)

**Date:** 2026-12-28 · **Status:** answered (HELD ×8, BROKEN ×1) · **Follows:** Spikes 336, 338, 339 (P518, P521, P522); Theorem 18 in `research/RAZOR_LAW.md`.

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

## Results

Run 2026-12-28 (`experiments/results/spike343.json`). L = −log P_u:

| case | u = 16 | 32 | 64 | 128 | 256 |
|---|---|---|---|---|---|
| p3 uniform | 33.71 | 64.53 | 131.40 | 277.61 | 597.27 |
| p3 gennorm4 | 30.68 | 55.00 | 104.06 | 204.37 | 410.82 |
| p3 gauss | 20.54 | 31.21 | 48.91 | 78.34 | 127.17 |
| p3 laplace | 15.02 | 18.59 | 22.90 | 28.18 | 34.72 |
| p3 cauchy | 10.55 | 11.32 | 12.05 | 12.76 | 13.45 |
| p4 uniform | 31.51 | 58.43 | 115.64 | 238.87 | 505.16 |
| p4 gennorm4 | 28.46 | 48.85 | 88.24 | 165.55 | 318.65 |
| p4 gauss | 18.29 | 25.46 | 35.65 | 50.05 | 70.34 |
| p4 laplace | 13.42 | 15.64 | 18.09 | 20.89 | 24.14 |
| p4 cauchy | 9.97 | 10.55 | 11.09 | 11.62 | 12.14 |

| ID | Verdict | Measured | Predicted |
|---|---|---|---|
| H343.1 | **HELD** | c = 0.3319 | ⅓ |
| H343.2 | **HELD** | c = 0.0819 | 1/12 = 0.0833 |
| H343.3 | **HELD** | γ = 0.727 | ⅔ |
| H343.4 | **HELD** | γ = 0.372 | ⅓ |
| H343.5 | **HELD** | c = 0.2485 | ¼ |
| H343.6 | **HELD** | c = −0.0010 | 0 (MDL line) |
| H343.7 | **HELD** | γ = 0.486 | ½ |
| H343.8 | **BROKEN** | γ = 0.389 | ¼ (band 0.15–0.35) |
| H343.9 | **HELD** | per doubling 0.699 (p = 3) and 0.521 (p = 4) | (3/p) ln 2 = 0.693 and 0.520 |

**Reading.**
- The dual-norm reading of Theorem 18 holds at two new slack exponents. The smallest non-zero coefficient in the series, 1/12 at (p, β) = (3, 4), is measured as 0.082. The MDL line moves to β = 4 at p = 4 (c = −0.001), and the Cauchy log rate scales as 1/p.
- One regime test failed. At p = 4 with Laplace (predicted u^0.25), the leading term is about 4 at u = 256. The fitted exponent, 0.39, reflects lower-order terms the range cannot separate. The sub-MDL character is still visible (L/u falls from 0.84 at u = 16 to 0.094 at u = 256), but the registered exponent band was missed.
- With Spikes 336, 338, 339 and 340, the law has now been tested in 23 (p, prior) cases, with two misses, both from slow convergence of lower-order terms.
