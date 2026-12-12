# Spike 252: Is β set by the directional convergence of the learned function? (after P378)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 249 (P378). With fixed norms and a fixed output scale, β still rises with training and falls as the scale grows, so the attained margin is not the universal state variable. The margin-flow theory says β measures how far the flow has converged in direction.

**State variable (scale-free).** For each net, the angle between its centred output vector on all 16 inputs at step t and at step t/2: θ_t = arccos⟨z_t, z_{t/2}⟩ / (‖z_t‖‖z_{t/2}‖). The median over fitted nets is taken. A small θ means the function's direction has stopped moving. The prediction is that β rises as log θ falls, with a single curve across arms.

## Design

- **Four arms on Spike 224's tasks** (200 n = 4 tasks × 10 seeds, width 32, init seed 22_400 for the unnormalised arm and 24_900 for the normalised arms):
  - **U:** unnormalised logistic GD, lr 0.3, centred output (as Spikes 224 and 239);
  - **N2, N4, N8:** Spike 249's normalised nets at s = 2, 4, 8.
- **Checkpoints:** t = 2,000, 4,000, 8,000, 16,000.
- **Measured:** θ_t and β at t = 4k, 8k and 16k, giving 12 points.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H252.1 | β is monotone in directional convergence across all arms | Spearman ρ(β, log θ) ≤ −0.80 over the 12 points | ρ > −0.40 |
| H252.2 | One curve serves all arms | Fit β = a + b·log θ on three arms and predict the fourth (leave one arm out): mean relative error ≤ 10% for every held-out arm | > 25% for any arm |

Anything between the bounds is NEITHER.

**Reported, without a verdict:** the same leave-one-arm-out test with the attained margin as predictor.
