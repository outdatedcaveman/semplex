# Spike 239: Does the attained margin predict β? (prospective test of β = β₀ + ln m)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 238 (P368). The plateaus under label smoothing fit β ≈ 1.198 + 0.988·ln m(ε) (exploratory, 3 points). **Theory:** `research/MARGIN_FLOW_THEORY.md`.

## Design

- **Training:** unsmoothed logistic, as Spike 224's GD arm (seed 22_400, lr 0.3, centred output).
- **Checkpoints:** t = 1,000, 4,000 and 16,000, so τ = 300, 1,200 and 4,800.
- **Recorded at each checkpoint:** each net's outputs on its seen cells.
- **Attained margin (primary):** for each net, m = the mean over seen cells of (2y − 1)·z; then the median over fitted nets. Under label smoothing at convergence every seen output sits at the optimum m(ε), so mean and min coincide. The mean is primary because it is the quantity the loss equalises.
- **Attained margin (secondary):** the same, with the minimum over seen cells in place of the mean.
- **Prediction (frozen):** β_pred = 1.198 + 0.988·ln m.
- **Observed:** β_obs, from the one-parameter path-norm law on this run's completions.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H239.1 | The mean attained margin predicts β | \|β_pred − β_obs\| / β_obs ≤ 0.05 at all three checkpoints | > 0.15 at any checkpoint |
| H239.2 | The same with the minimum margin | Same bars | Same bars |

Anything between the bounds is NEITHER.
