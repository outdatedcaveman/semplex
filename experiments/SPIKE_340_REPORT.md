# Spike 340: is depth a tail exponent? (exact quadrature)

**Date:** 2026-12-28 · **Status:** answered (HELD ×3, BROKEN ×1) · **Follows:** Spikes 336, 338 (P518, P521); Proposition 19 in `research/RAZOR_LAW.md`.

## Question

A product of L independent N(0,1) factors has the tail exp(−(L/2)|x|^{2/L}). Theorem 18 at p = 1 then predicts:
- depth 2 lies on the MDL line, Θ(u), with the same linear rate as a Laplace prior, whose tail exp(−|x|) is identical to leading order;
- depth 3 gives Θ(u^{2/3});
- depth 4 gives Θ(u^{1/2}).

Each depth should match, to leading order, a single-layer prior with the predicted effective tail.

## Design

- One AND unit with Laplace(0,1) inert weights (exact correctness, as in Spikes 336 and 338).
- Active weights i.i.d. from one of:
  - prodL, the product of L N(0,1) factors (L = 2, 3, 4). Its log density comes from a log-domain convolution of the density of log|N| (`experiments/razorquad.py`).
  - matchL, a generalised normal ∝ exp(−(L/2)|x|^{2/L}): Laplace for L = 2, exp(−1.5|x|^{2/3}) for L = 3, exp(−2|x|^{1/2}) for L = 4.
- Quadrature `log_P_p1`, as in Spike 336. u = 16…256.
- Statistics as in Spike 339: c from a four-parameter fit and γ from a scanned fit, both on u = 32…256. Depth 1 (Gaussian) is Spike 338's L(256) = 779.81, with the same estimator.

**Checks before registration** (`check`):
- *L = 2 density table* against the closed form K0(|x|)/π: max |Δ log p| = 0.0012.
- *Quadrature against Monte Carlo at u = 4* (4·10⁶ draws each):

  | prior | z |
  |---|---|
  | prod2 | −0.47 |
  | prod3 | −1.21 |
  | prod4 | −0.23 |
  | match2 | −0.23 |
  | match3 | −0.16 |
  | match4 | −0.50 |

- *Refinement at u = 256* (all nodes doubled): changes of 0.046 (prod2), 0.134 (prod3) and 0.116 (prod4) nats, out of L ≈ 10², which is negligible for every criterion below.

## Hypotheses

| ID | Hypothesis | Held if | Broken otherwise |
|---|---|---|---|
| H340.1 | depth 2 lies on the MDL line, at Laplace's rate | \|c(prod2)\| ≤ 0.03 and \|L_prod2(256) − L_Laplace(256)\|/256 ≤ 0.06 | |
| H340.2 | depth 3: Θ(u^{2/3}), matching exp(−1.5\|x\|^{2/3}) | 0.57 ≤ γ ≤ 0.77, and L_prod3/L_match3 at 256 in [0.85, 1.15] and closer to 1 than at u = 32 (or within 0.05) | |
| H340.3 | depth 4: Θ(u^{1/2}), matching exp(−2\|x\|^{1/2}) | 0.40 ≤ γ ≤ 0.60, plus the same ratio test | |
| H340.4 | razor decreases with depth | L(256): depth 1 (779.81) > depth 2 > depth 3 > depth 4 | |

## Results

Run 2026-12-28 (`experiments/results/spike340.json`). L = −log P_u:

| prior | u = 16 | 32 | 64 | 128 | 256 |
|---|---|---|---|---|---|
| prod2 | 31.50 | 56.28 | 104.97 | 201.44 | 393.35 |
| match2 (Laplace) | 28.43 | 52.30 | 100.03 | 195.49 | 386.38 |
| prod3 | 28.85 | 44.72 | 70.49 | 112.33 | 180.10 |
| match3 | 23.32 | 37.69 | 61.92 | 102.20 | 168.42 |
| prod4 | 27.35 | 38.37 | 53.86 | 75.66 | 106.48 |
| match4 | 19.91 | 29.20 | 42.98 | 63.09 | 92.24 |

| ID | Verdict | Measured |
|---|---|---|
| H340.1 | **HELD** | c(prod2) = −0.002; L/u gap to Laplace at 256 = 0.027 |
| H340.2 | **HELD** | γ(prod3) = 0.691 (match3 0.693; prediction ⅔); ratio 1.186 (u = 32) → 1.069 (u = 256) |
| H340.3 | **BROKEN** | γ(prod4) = 0.516 (match4 0.514; prediction ½) passes; ratio 1.314 (u = 32) → 1.154 (u = 256) fails the [0.85, 1.15] bound by 0.004 |
| H340.4 | **HELD** | L(256): 779.8 (depth 1) > 393.3 > 180.1 > 106.5 |

**Reading.**
- Depth acts as a tail exponent, as Proposition 19 predicts:
  - depth 2 lies on the MDL line, at the Laplace rate;
  - depth 3 is Θ(u^{2/3});
  - depth 4 is Θ(u^{1/2}), with fitted exponents matching the single-layer priors exp(−(L/2)|x|^{2/L}) to within 0.002.
- The depth-4 verdict is BROKEN by its leading-order ratio test only. The ratio falls at every doubling (1.374, 1.314, 1.253, 1.199, 1.154), but slowly. The product density's polynomial prefactor and its log-divergence at 0 add lower-order terms that are relatively larger when the leading term is only u^{1/2}. The exponent is confirmed; the matched constant is approached more slowly than the registered bound required.
- Going from depth 1 to depth 4 cuts the prior cost of 256 irrelevant inputs from 780 to 106 nats.
