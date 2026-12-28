# Spike 340: is depth a tail exponent? (exact quadrature)

**Date:** 2026-12-28 · **Status:** pre-registered · **Follows:** Spikes 336, 338 (P518, P521); Proposition 19 in `research/RAZOR_LAW.md`.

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
