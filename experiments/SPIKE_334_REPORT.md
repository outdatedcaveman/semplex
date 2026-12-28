# Spike 334: out-of-sample test of the revised W = 2 law (5^u·quadratic + cubic)

**Date:** 2026-12-28 · **Status:** pre-registered (predictions committed; no count yet) · **Follows:** Spike 333 (H333.1 BROKEN; revised form found post hoc).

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

(none yet)
