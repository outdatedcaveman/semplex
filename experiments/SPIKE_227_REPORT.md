# Spike 227: Is β a function of effective training time (learning rate × steps), saturating toward a ceiling?

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 224 and 225 (P354, P356: under GD at lr 0.3, β rises from 2.09 at 25 steps to 3.79 at 64k steps, with shrinking gains). **Gaps:** U1, E2.

## Why this test

If β measures how far the dynamics has annealed, it should depend on gradient-flow time τ = η·t, not on the step count. Halving the learning rate should then stretch the β curve by exactly 2 in steps. The test is prospective: the lr 0.3 curve is already measured, and the lr 0.15 values are predicted from it before training.

## Design

- **Training.** Spike 224's GD trainer and tasks with every setting unchanged (seeds 22_400, 200 tasks × 10 seeds, tanh, width 32), except lr = 0.15.
- **Checkpoints** at steps 2,000, 8,000 and 32,000 (τ = 300, 1,200 and 4,800).
- **Prediction.** β_pred(t) is the lr 0.3 curve (P354 and P356 combined, 25–64k steps) interpolated linearly in log t at t′ = t/2, i.e. steps 1,000, 4,000 and 16,000.
- **Saturating form**, fitted to the lr 0.3 curve before this run: β(τ) = β∞ − c·τ^(−γ), by nonlinear least squares. It is reported with the run.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H227.1 | β depends on τ = η·t: the lr 0.15 curve is the lr 0.3 curve stretched by 2 | \|β − β_pred\| / β_pred ≤ 0.05 at all 3 checkpoints | > 0.15 at any checkpoint |
| H227.2 | β saturates at a finite ceiling near 4 | the fitted β∞ ∈ [3.8, 4.6] with γ > 0 | β∞ outside [3.5, 5.5], or no convergence |

Anything between the two bounds is NEITHER. Values are rounded to 6 decimals before comparison.
