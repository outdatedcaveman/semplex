# Spike 339: the razor law at p = 2: does probable correctness halve the razor?

**Date:** 2026-12-28 · **Status:** pre-registered · **Follows:** Spikes 336, 338 (p = 1, P518, P521); Theorem 18 in `research/RAZOR_LAW.md`.

## Question

Theorem 18 says the razor depends only on the slack exponent p and the prior tail β. Spikes 336 and 338 confirmed p = 1, exact correctness on every Boolean inert pattern. This spike tests p = 2: the unit must be correct with high probability over random inert inputs, which by the central limit theorem is ‖v‖₂ ≤ margin.

Predictions, −log P_u ≍:

| active prior | β | prediction (p = 2) | same prior at p = 1 (confirmed) |
|---|---|---|---|
| uniform | ∞ | ½·u log u | u log u |
| gen. normal exp(−x⁴) | 4 | ¼·u log u | ¾·u log u |
| Gaussian | 2 | Θ(u): the MDL line | ½·u log u |
| Laplace | 1 | Θ(u^{1/2}) | Θ(u) |
| Cauchy | polynomial | Θ(log u): ≈ (3/2)·ln 2 ≈ 1.04 per doubling | Θ(log u), 3 ln 2 per doubling |

## Design

- One AND threshold unit, inert weights N(0,1), accepted iff ‖v‖₂ ≤ min(μ₊, μ₋), with z = 1.
- G = P(χ²_u ≤ M²) is exact (regularised gamma, splined in log M).
- Quadrature: `experiments/razorquad.py`, `log_P_p2`. The integrand peaks at α = (⅔, ⅔), so the parameter triangle is split along the three kink lines into six triangles with that apex.
- u = 16, 32, 64, 128, 256.
- *Statistics (lesson of Spike 336).*
  - c: least-squares fit of L = c·u log u + a·u + b·log u + d on u = 32…256.
  - γ: fit of L = A·u^γ + b·log u + d, with γ scanned.

**Checks before registration** (`check`):
- Spline against direct evaluation at u = 256: 8·10⁻⁷.
- Quadrature against plain Monte Carlo at u = 4 (4·10⁶ draws each):

  | prior | quadrature | Monte Carlo | z |
  |---|---|---|---|
  | uniform | 9.05e−7 | 1.0e−6 ± 0.5e−6 | −0.19 |
  | β = 4 | 1.03e−6 | 1.0e−6 ± 0.5e−6 | +0.06 |
  | Gaussian | 6.13e−6 | 6.75e−6 ± 1.3e−6 | −0.48 |
  | Laplace | 1.08e−5 | 1.25e−5 ± 0.18e−5 | −0.95 |
  | Cauchy | 4.60e−5 | 4.85e−5 ± 0.35e−5 | −0.71 |

- Refinement at u = 256 (all nodes doubled): changes of ≤ 1·10⁻¹¹ (uniform, Gaussian, Laplace) and 6·10⁻⁵ (Cauchy).

## Hypotheses

| ID | Hypothesis | Held if | Broken otherwise |
|---|---|---|---|
| H339.1 | uniform: c = ½ | \|c − 0.5\| ≤ 0.03 | |
| H339.2 | β = 4: c = ¼ | \|c − 0.25\| ≤ 0.03 | |
| H339.3 | Gaussian on the MDL line: c = 0 | \|c\| ≤ 0.03 | |
| H339.4 | Laplace: Θ(u^{1/2}) | 0.4 ≤ γ ≤ 0.6 and L(256)/256 < L(128)/128 | |
| H339.5 | Cauchy: Θ(log u) | 0.5 ≤ L(256) − L(128) ≤ 2.0 | |
