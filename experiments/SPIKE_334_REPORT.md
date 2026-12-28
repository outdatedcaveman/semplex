# Spike 334: out-of-sample test of the revised W = 2 law (5^u·quadratic + cubic)

**Date:** 2026-12-28 · **Status:** answered (HELD) · **Follows:** Spike 333 (H333.1 BROKEN; revised form found post hoc).

## Predictions (from Spike 333's post-hoc fits on u = 0…7, which passed at u = 8)

- f = 1: N_u = 5^u(14,000 + 10,400u + 1,920u²) + 400 + (3,664/3)u + 1,248u² + (1,568/3)u³, so **N₉ = 513,906,743,504**.
- f = 3: N_u = 5^u(13,800 + 10,320u + 1,920u²) + 200 + (2,656/3)u + 1,136u² + (1,568/3)u³, so **N₉ = 512,109,856,208**.

## Setup

`experiments/slackfree2.py` at m = 2, W = 2, u = 9. Script `python -m experiments.spike334 run` / `analyse`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H334.1 | The revised form holds out of sample | both N₉ equal the predictions | either differs |

## Results

Run 2026-12-28 (`experiments/results/spike334.json`).

| ID | Verdict | Measured |
|---|---|---|
| H334.1 | **HELD** | N₉ = 513,906,743,504 (f = 1) and 512,109,856,208 (f = 3), both exactly as predicted |

**Reading.** At W = 2 the one-unit counts are 5^u·(integer quadratic) + (cubic polynomial). The exponential part's degree is W, one from the free unit's threshold range and W − 1 from the needed unit's slack. The polynomial part's degree is 3.

Summary of the exponential-polynomial law so far:
- W = 1: 3^u·(linear) + linear (P510, P511).
- W = 2: 5^u·(quadratic) + cubic (this spike).
