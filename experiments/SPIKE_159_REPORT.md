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

`experiments/results/spike159.json`; raw outputs in `spike159_raw/` (fine-dictionary LP solutions; width-32 nets, fit 1.0).

| LP dictionary \ nets | width 8 | width 32 |
|---|---|---|
| coarse (4,000 × 4) | 0.765 | 0.720 |
| fine (16,000 × 6) | 0.750 | 0.765 |

### Verdicts

- **H159.1 BROKEN.** The finer dictionary does not move the LP toward width-8 nets (0.750 vs 0.765).
- **H159.2 NEITHER.** Width-32 nets match the fine LP at 0.765, against 0.750 for width 8 (+0.015, bar +0.03).
- **H159.3 BROKEN.** The best pairing reaches 0.765 (bar 0.85, broken ≤ 0.78).

### What this means

- **The path-norm description has a real ceiling near 76%.** Neither refining the convex problem nor widening the nets closes the gap. The ℓ₁ path norm explains about three quarters of the nets' completion choices at n = 4; the remaining quarter needs another term.
- This bounds the steepest-descent derivation: it captures the dominant bias but not all of it. Candidates for the rest:
  - the logistic loss at *finite* time, where nets are far from the max-margin limit the LP describes;
  - the tanh nonlinearity's saturation (the path norm is exact for homogeneous units, and tanh is not);
  - the specific Adam geometry.
- **For the theory:** "nets select the minimum-path-norm completion" is a strong approximation (76%, against 16% for circuit cost and 28% for the kernel norm), not an exact law.
