# Spike 329: does the exact exponential-polynomial law hold at three inputs? (Theorem 6 made exact, generality)

**Date:** 2026-12-28 · **Status:** pre-registered (predictions committed; no new count yet) · **Follows:** Spike 327 (P510).

## Question

At m = 2, W = 1, every one-unit function (w* = 1) has N_u = 3^u(a·u + b) + c·u + d exactly (P510). Does the same four-parameter form hold at m = 3 for all 54 one-unit functions (those computable by one unit with weights in {−1, 0, 1})?

## Predictions

The form is fitted on the frozen counts u = 0…3 (Spike 290, m = 3). All 54 fits have integer coefficients and fall into four classes (`experiments/results/spike329_pred.json`):

| class | example | (a, b, c, d) | predicted N₄ | N₅ | N₆ |
|---|---|---|---|---|---|
| 3-input AND type (16) | f = 1 | (504, 2384, 16, 184) | 356,648 | 1,191,936 | 3,942,712 |
| 2-input AND type (24) | f = 3 | (504, 2328, 16, 32) | 351,960 | 1,178,176 | 3,901,736 |
| literal (6) | f = 15 | (504, 2304, 16, 24) | 350,008 | 1,172,336 | 3,884,232 |
| majority type (8) | f = 23 | (504, 2288, 16, −8) | 348,680 | 1,168,416 | 3,872,536 |

Consistency check, built into the law: a function of m inputs that ignores one input is a function of m − 1 inputs with one more inert input. So the 2-input AND and literal classes at m = 3 must equal the m = 2 laws shifted by one, and their predictions do (351,960 and 350,008 are P510's u = 5 values). The new content is in the 3-input AND and majority classes.

**Disclosure.** The direct u = 4 counts (`experiments/results/spike326_raw.txt`, frozen, all 256 functions) were computed for Spike 326. Of the 54 functions here, I had looked at three of them (f = 128, 170, 232).

## Setup

- **u = 4:** the frozen direct counts, for all 54 functions.
- **u = 5, 6:** `experiments/slackfree2.py` (exact by Theorem 15), for one representative per class (f = 1, 3, 15, 23).
- **Script.** `python -m experiments.spike329 run` / `analyse` → `experiments/results/spike329.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H329.1 | The four-parameter law holds at u = 4 for every one-unit function | 54/54 direct counts equal the predictions | any differs |
| H329.2 | It continues at u = 5, 6 | the 8 representative cells equal the predictions | any differs |

## Results

(none yet)
