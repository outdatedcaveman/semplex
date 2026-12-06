# Spike 159: Does the minimum-path-norm LP converge to the nets? A finer dictionary and wider nets

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 155 (P282: the minimum-ℓ₁-path-norm completion matches width-8 nets' modal completion on 76.5% of n = 4 tasks). **Gaps:** A3, E2.

## Why this test

If the ℓ₁ path norm is the true objective, the residual gap in Spike 155 should shrink from both sides:
- **on the LP side,** with a finer unit dictionary, which approximates the infinite-width problem better;
- **on the net side,** with wider nets, which are closer to the infinite-width regime the convex problem describes.

If neither moves, 76.5% is the objective's real accuracy, and something beyond the path norm decides the remaining quarter.

## Design

- **Tasks.** Spike 139's 200 n = 4 tasks.
- **LP.**
  - `coarse`: Spike 155's dictionary, 4,000 directions × 4 scales, reused from its raw output.
  - `fine`: 16,000 directions (seed 15,900) × 6 scales r ∈ {0.5, 1, 2, 4, 8, 16}.
  - The LP is unchanged otherwise.
- **Nets.**
  - Width 8: Spike 139's nets, reused.
  - Width 32: new, `spike36.train(4, …, m = 32)`, same recipe (tanh, AdamW lr 0.03, wd 0.03, 3,000 steps, out-scale 0.5), 10 seeds, seed 15,910.
- **Measure.** `mode_match`: the share of tasks where the LP completion equals the nets' modal completion, scored as in Spike 155.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H159.1 | A finer dictionary moves the LP toward the nets | `mode_match`(fine, width 8) ≥ `mode_match`(coarse, width 8) + 0.03 | ≤ coarse |
| H159.2 | Wider nets move toward the LP | `mode_match`(fine, width 32) ≥ `mode_match`(fine, width 8) + 0.03 | ≤ width 8 |
| H159.3 | At the best pairing the path norm reaches the target | max over the four pairings ≥ 0.85 | ≤ 0.78 |

Anything else is *neither*.

**Pre-stated reading.**
- **H159.2–3 held:** the path norm *is* the infinite-width objective, and finite nets approach it with width. The theorem target is confirmed.
- **Both H159.1 and H159.2 broken:** the 76.5% is a real ceiling of the path-norm description, and a quarter of the nets' choices needs another term.

## Commands

```
python -m experiments.spike159 run
python -m experiments.spike159 analyse
```

## Results

(to be filled after the run)
