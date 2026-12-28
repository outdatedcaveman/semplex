# Spike 333: the exponential-polynomial law at W = 2, and where the W = 1 slope comes from

**Date:** 2026-12-28 · **Status:** pre-registered (predictions committed; no new count yet) · **Follows:** Spikes 327, 329 (P510, P511).

## Question

At W = 1, one-unit functions satisfy N_u = 3^u(c₁u + c₀) + 16u + d, with c₁ = 168 (m = 2) and 504 (m = 3).

**Post-hoc decomposition of the slope (an explanation to be tested, not yet a theorem).** In c₁ = 2·3^m·K₁ + 2·3^{m−1}·K₂:
- the first term is the free unit's threshold range, 2(m + u)W + 2, times its 3^{m+u} weight vectors;
- the second term is the units that are on everywhere, 3^{n−1}(2n + 3) of them;
- K₁ = 8 and K₂ = 4 fit both m = 2 (168 = 144 + 24) and m = 3 (504 = 432 + 72).

So c₁ = 56·3^{m−1}.

At W = 2 the needed unit has slack (degree W − 1 = 1 in u), and the threshold range adds one more degree, so the form should be

  N_u = 5^u·(a + b·u + c·u²) + (d + e·u + f·u²).

## Predictions

The six coefficients are fitted on u = 0…5: frozen Spike 291 counts for u ≤ 4, and slackfree2 for u = 5. Predictions for u = 6, 7, 8, from `experiments/results/spike333_pred.json`:

| f | coefficients (a, b, c ; d, e, f) | N₆ | N₇ | N₈ |
|---|---|---|---|---|
| 1 (AND type) | 14490, 255688/25, 48392/25 ; −90, 176, 1640 | 2,274,116,256 | 14,135,312,752 | 86,013,262,528 |
| 3 (literal) | 14290, 253688/25, 48392/25 ; −290, −160, 1528 | 2,263,485,008 | 14,075,929,712 | 85,685,127,472 |

The non-integer coefficients are allowed: binomial-type polynomials need not have integer coefficients. The predictions themselves are integers.

## Setup

- **Counts.** `experiments/slackfree2.py` (exact, Theorem 15) at m = 2, W = 2, u = 6, 7, 8.
- **Script.** `python -m experiments.spike333 run` / `analyse` → `experiments/results/spike333.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H333.1 | The W = 2 law has the form 5^u·(quadratic) + (quadratic) | all 6 cells equal the predictions | any differs |

## Results

(none yet)
