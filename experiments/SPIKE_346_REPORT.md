# Spike 346: the slowly converging razor regimes at very large u (up to 2^20)

**Date:** 2026-12-30 · **Status:** answered (HELD ×5) · **Follows:** Spike 340 (H340.3 BROKEN: depth-4 ratio converging slowly) and Spike 343 (H343.8 BROKEN: p = 4 Laplace, γ = 0.389 against ¼); Theorem 18 and Proposition 19 in `research/RAZOR_LAW.md`.

## Question

Two earlier misses of the razor law were blamed on slowly decaying lower-order terms, not on a wrong exponent.
- **Spike 343, p = 4 with a Laplace active prior.** Predicted −log P_u = Θ(u^{β/p}) = Θ(u^{1/4}). The fit on u = 32…256 gave γ = 0.389.
- **Spike 340, depth 4.** A product of four Gaussian factors should act like the density exp(−2|x|^{1/2}) (β_eff = ½). The ratio L_prod/L_match fell at every doubling (1.374 → 1.154 by u = 256) but missed the [0.85, 1.15] band.

If the blame is right, pushing u to 2^20 (4096 times further) should bring both into their bands. If the exponents are wrong, the fits will stay away from the predictions.

## Design

- **Model.** The same as Spikes 339 and 343: one AND unit with two active weights and a bias; u inert inputs.
  - Slack: ‖v‖_p ≤ min margin. Inert density ∝ exp(−|v|^p), so ‖v‖_p^p ~ Gamma(u/p, 1) exactly.
- **Cases:**

  | case | active prior | p | prediction |
  |---|---|---|---|
  | p4_laplace | Laplace (β = 1) | 4 | γ = ¼ |
  | p1_prod4 | product of 4 standard Gaussians | 1 | γ = ½ (β_eff = ½) |
  | p1_match4 | exp(−2\|x\|^{1/2}) | 1 | γ = ½ |
  | p1_prod3 | product of 3 standard Gaussians | 1 | γ = ⅔ (β_eff = ⅔) |
  | p1_match3 | exp(−1.5\|x\|^{2/3}) | 1 | γ = ⅔ |

- u ∈ {2^8, 2^10, …, 2^20}. The exponent γ is fitted on the top four points (2^14…2^20) with `razorquad.gamma_fit`, as in earlier spikes.
- **Quadrature.** `experiments/razorquad4.py`, new for this spike:
  - At u = 2^20 the constraint switches on inside a log-window of width about (1/p)·√(p/u). The spline on G used by razorquad2/3 would miss it.
  - So G = P(Gamma(u/p, 1) ≤ M^p) is evaluated exactly at every node.
  - The radial grid is three Gauss–Legendre blocks per angular node, centred at t* = log(M*/m(α)) with M* = (u/p)^{1/p}.
  - Product-of-Gaussian log densities are tabulated by log-space convolution up to |x| = e^22.
- **Checks before registration** (`check`, after the restart; the first check was killed by a container restart before printing):

  - Refinement at u = 2^20: base grid (ntau 160, neta 48, 300+300+300 radial) against a doubled grid (320, 96, 600+600+600). Change in log P:
    - p4_laplace: −3.5·10⁻¹⁰;
    - p1_prod4: −4.6·10⁻⁶;
    - p1_match3: −5.6·10⁻³.
  - The largest of these is about 10⁻⁶ of L(2^20) for that case (L ~ u^{2/3}, order 10⁴). That is far below every tolerance in the hypotheses.
  - The base grid is used for the run.

## Hypotheses

| ID | Hypothesis | Held if | Broken otherwise |
|---|---|---|---|
| H346.1 | p = 4 Laplace reaches its exponent | 0.18 ≤ γ(p4_laplace) ≤ 0.32 | |
| H346.2 | depth 4 is β_eff = ½ | 0.45 ≤ γ ≤ 0.55 for both p1_prod4 and p1_match4 | |
| H346.3 | depth 3 is β_eff = ⅔ | 0.60 ≤ γ ≤ 0.73 for both p1_prod3 and p1_match3 | |
| H346.4 | the depth-4 constant converges | \|L_prod4/L_match4 − 1\| ≤ 0.05 at u = 2^20, and \|ratio − 1\| falls at every step | |
| H346.5 | the depth-3 constant converges | \|L_prod3/L_match3 − 1\| ≤ 0.03 at u = 2^20, and \|ratio − 1\| falls at every step | |

**What each outcome means.**
- If H346.1–3 hold, the two earlier misses were finite-u effects, and the exponent part of the law stands at every tested point.
- If H346.4 or H346.5 fails while the γ hypotheses hold, the constant of Proposition 19's matching is not exactly the matched density's. That would be a correction to the statement "depth L ≡ exp(−(L/2)|x|^{2/L})", to be recorded as such.

## Results

Run on 2026-12-30, from commit 651e02f (checks recorded before the run). Results file: `experiments/results/spike346.json`.

**−log P_u** for each case, with the prod/match ratios:

| u | p4_laplace | p1_prod4 | p1_match4 | p1_prod3 | p1_match3 | ratio 4 | ratio 3 |
|---|---|---|---|---|---|---|---|
| 2^8 | 24.14 | 144.77 | 129.21 | 259.95 | 247.37 | 1.1205 | 1.0509 |
| 2^10 | 32.46 | 291.59 | 272.67 | 694.65 | 678.85 | 1.0694 | 1.0233 |
| 2^12 | 44.11 | 584.43 | 562.26 | 1832.65 | 1813.75 | 1.0394 | 1.0104 |
| 2^14 | 60.54 | 1169.17 | 1143.82 | 4772.06 | 4750.16 | 1.0222 | 1.0046 |
| 2^16 | 83.75 | 2337.68 | 2309.17 | 12296.24 | 12271.41 | 1.0123 | 1.0020 |
| 2^18 | 116.56 | 4673.68 | 4642.03 | 31444.80 | 31417.01 | 1.0068 | 1.0009 |
| 2^20 | 162.95 | 9344.65 | 9309.87 | 79996.45 | 79965.73 | 1.0037 | 1.0004 |

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H346.1 | **HELD** | γ(p4_laplace) = 0.2505 | [0.18, 0.32]; prediction ¼ |
| H346.2 | **HELD** | γ(prod4) = 0.5000, γ(match4) = 0.5000 | [0.45, 0.55]; prediction ½ |
| H346.3 | **HELD** | γ(prod3) = 0.6695, γ(match3) = 0.6695 | [0.60, 0.73]; prediction ⅔ |
| H346.4 | **HELD** | ratio₄(2^20) = 1.0037, falling at every step from 1.120 at 2^8 | within 0.05 of 1, monotone |
| H346.5 | **HELD** | ratio₃(2^20) = 1.0004, falling at every step from 1.051 at 2^8 | within 0.03 of 1, monotone |

## What this means

- **Both earlier misses were finite-u effects.**
  - The p = 4 Laplace exponent was 0.389 on u = 32…256 (Spike 343). On 2^14…2^20 it is 0.2505, against the predicted ¼.
  - The depth-4 constant ratio, 1.154 at u = 256 (Spike 340), keeps falling and reaches 1.0037 at 2^20. Its distance from 1 roughly halves per factor of 4 in u, consistent with a lower-order term of relative size O(u^{−1/2}).
  - At depth 3 the gap shrinks faster: 0.0004 at 2^20, quartering per factor of 4.
- **The exponent part of the razor law has no open miss left.** All tested (p, prior) points agree with Theorem 18 and Proposition 19 once u is large enough.
- **Proposition 19's matching holds to leading constant, not only to exponent.** A depth-L product of Gaussians and the density exp(−(L/2)|x|^{2/L}) give the same −log P_u to relative error O(u^{−1/2}) or better.
- **Caveat.** The fits use exact quadrature of the model, not training. The u range is reached only numerically.

