# Spike 327: an exact exponential-polynomial law for grid counts (Theorem 6 made exact)

**Date:** 2026-12-28 · **Status:** answered (HELD ×3) · **Follows:** Spike 326 (P507), Theorem 6.

## Question

Theorem 6 gives only the exponential rate: log_{2W+1} N_u / u → w − w*. The slack-region picture (Theorem 15 with free units) suggests a sharper, exact form:

  **N_u(f) = Σ_{j=0}^{w−w*} (2W+1)^{j·u} · P_j(u),**

with polynomials P_j. Each free unit contributes a factor (2W+1)^u from its unconstrained inert weights. Its threshold range, which grows linearly with n = m + u, and the needed units' slack add polynomial factors.

For [2,1] networks at W = 1, m = 2:
- the 12 one-unit functions (literals and AND-type, w* = 1) should satisfy N_u = 3^u(a·u + b) + (c·u + d) exactly;
- the constants (w* = 0) should satisfy N_u = 9^u·Q₂(u) + 3^u·Q₁(u) + Q₀(u) with deg Q_j ≤ 2;
- XOR/XNOR (w* = w = 2) should be constant (Theorem 3).

**Disclosure.** Fitting the one-unit form on the frozen counts u = 0…3 (Spike 290) also reproduces the frozen u = 4, 5 exactly; I checked those two before registering. The fitted coefficients are
- AND-type (f = 1, 2, 4, 7, 8, 11, 13, 14): (a, b, c, d) = (168, 608, 16, 16);
- literals (f = 3, 5, 10, 12): (168, 600, 16, 8).

## Predictions (committed in `experiments/results/spike327_pred.json`)

| class | u = 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|
| AND-type | 1,178,176 | 3,901,736 | 12,807,216 | 41,728,120 | 135,104,288 |
| literal | 1,172,336 | 3,884,232 | 12,754,720 | 41,570,648 | 134,631,888 |
| XOR, XNOR | 16 | 16 | 16 | 16 | 16 |

Constants: Q₂, Q₁, Q₀ (9 coefficients) are fitted on u = 0…8 and must then predict u = 9 and 10 exactly.

## Setup

- **Counts for u = 6…10.** These are beyond the direct counters (n ≤ 7), so they come from `experiments/slackfree2.py`. It is the Spike 326 formula (P507, exact by Theorem 15 and confirmed 9/9 out of sample), with a closed-form fast path for box-shaped regions. Before registration it reproduced the frozen counts at u = 3 and 5 for f = 0, 1, 3, 6, 8, 15.
- **Method speed-up before any verdict (recorded).** The set-based dynamic programme in `slackfree2.py` took over 20 minutes for the non-box regions at u = 8. It was replaced by an equivalent pruned enumeration over multisets of non-zero inert vectors, weighted by multinomials. Before use, the new version reproduced u = 3 and 5 (frozen counts) and u = 6 and 7 (the old version's output) exactly for all 16 functions.
- **Script.** `python -m experiments.spike327 run` / `analyse` → `experiments/results/spike327.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H327.1 | One-unit functions follow 3^u(au + b) + cu + d exactly | all 12 functions match at u = 6…10 (60 cells) | any cell differs |
| H327.2 | Constants follow 9^u Q₂ + 3^u Q₁ + Q₀ (deg ≤ 2) | the fit on u = 0…8 predicts u = 9, 10 exactly for f = 0 and 15 | any differs |
| H327.3 | XOR/XNOR constant | 16 at u = 6…10 | any differs |

## Results

Run 2026-12-28 (`experiments/results/spike327.json`, raw `spike327_raw.json`).

| ID | Verdict | Measured |
|---|---|---|
| H327.1 | **HELD** | all 60 cells (12 functions × u = 6…10) equal the predictions made from u ≤ 3 |
| H327.2 | **HELD** | the constants' fit on u = 0…8 predicts u = 9 and 10 exactly |
| H327.3 | **HELD** | XOR, XNOR: 16 at every u ≤ 10 |

**The exact laws (m = 2, W = 1, all u ≤ 10):**
- constants: N_u = 9^u·(75,004 + 49,344u + 8,108u²); the 3^u and polynomial parts vanish;
- AND-type: N_u = 3^u·(168u + 608) + 16u + 16;
- literals: N_u = 3^u·(168u + 600) + 16u + 8;
- XOR, XNOR: N_u = 16.

**Reading.**
- The counts are exponential polynomials, Σ_j 3^{ju}·P_j(u), with j running up to the number of free units w − w*. This turns Theorem 6's exponential rate into an exact law with explicit polynomial corrections.
- The two-free-unit (constant) case has *no* lower-order terms. Its count is (free-unit configurations)² times gate multiplicities, and the free units' threshold ranges supply the quadratic.
