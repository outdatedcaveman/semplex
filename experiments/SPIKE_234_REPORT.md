# Spike 234: Does squared loss freeze β? (the margin-flow mechanism of the selection law)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 224, 225 and 227 (P354, P356, P359). Under logistic loss, β rises with flow time τ = lr·t and saturates. **Theory:** `research/MARGIN_FLOW_THEORY.md`, prediction 1.

## Design

- **Same setting as Spike 224's GD arm:** Spike 139's 200 n = 4 tasks × 10 seeds, width 32, the same init (seed 22_400) and the same centred output z = g − g₀.
- **The only changes:** the loss and the learning rate. The loss is squared, ½·Σ_seen (z − (2y − 1))² / |seen|. The learning rate is 0.1 (squared-loss gradients are not bounded).
- **Checkpoints:** t = 1,000, 4,000 and 16,000, so τ = 100, 400 and 1,600.
- **Measurement:** β at each checkpoint, by the one-parameter path-norm law (Spike 224's analysis).
- **Logistic reference:** the lr 0.3 β curve (Spikes 224–225) interpolated in log τ at the same τ. P359 makes that curve valid for any learning rate.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H234.1 | Squared loss freezes β after interpolation | β_MSE(τ 1,600) − β_MSE(τ 400) ≤ 0.05 | ≥ 0.15 |
| H234.2 | Without the margin flow, selection is less sharp | β_MSE(τ 1,600) ≤ 0.8 · β_logistic(τ 1,600) | β_MSE(τ 1,600) ≥ β_logistic(τ 1,600) |

Anything between the bounds is NEITHER.

**Guard:** fewer than 50% of nets fitted at τ = 400 gives NO VERDICT.
**Reported, without a verdict:** the logistic curve's own rise between τ = 400 and τ = 1,600, as the comparison.
