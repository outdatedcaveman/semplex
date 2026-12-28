# Spike 333: the exponential-polynomial law at W = 2, and where the W = 1 slope comes from

**Date:** 2026-12-28 · **Status:** answered (BROKEN) · **Follows:** Spikes 327, 329 (P510, P511).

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

Run 2026-12-28 (`experiments/results/spike333.json`, raw `spike333_raw.json`).

| f | u | predicted | counted |
|---|---|---|---|
| 1 | 6 | 2,274,116,256 | 2,273,915,552 |
| 1 | 7 | 14,135,312,752 | 14,131,499,376 |
| 1 | 8 | 86,013,262,528 | 85,969,107,648 |
| 3 | 6 | 2,263,485,008 | 2,263,284,304 |
| 3 | 7 | 14,075,929,712 | 14,072,116,336 |
| 3 | 8 | 85,685,127,472 | 85,640,972,592 |

| ID | Verdict | Measured |
|---|---|---|
| H333.1 | **BROKEN** | all 6 cells differ (e.g. u = 6: predicted 2,274,116,256, counted 2,273,915,552) |

**The assumed form 5^u·(quadratic) + (quadratic) is wrong at W = 2.**

*Post-hoc exploration (not a verdict).* I fitted three candidate forms on u = 0…7 and checked them at u = 8. Only one fits, with a zero residual at u = 8 for both functions:

  N_u = 5^u·(14,000 + 10,400u + 1,920u²) + 400 + (3,664/3)u + 1,248u² + (1,568/3)u³  (f = 1),
  N_u = 5^u·(13,800 + 10,320u + 1,920u²) + 200 + (2,656/3)u + 1,136u² + (1,568/3)u³  (f = 3).

- The exponential part is an integer quadratic, 80·(175 + 130u + 24u²) for f = 1.
- The polynomial part is **cubic**, not quadratic. One degree more than assumed comes from configurations where the second unit is not free but its threshold still ranges over a u-dependent interval.
- The form was chosen among three after seeing the data, so it is tested out of sample in Spike 334: predicted N₉ = 513,906,743,504 (f = 1) and 512,109,856,208 (f = 3).
