# Spike 357: training length and optimiser as sources of the feature-learning razor

**Date:** 2026-12-30 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 356 (P540: 80 % of the extra essential-variable razor is present without weight decay, so it is made by the dynamics).

## Question

If the razor is made by the dynamics, it should build up with training time; Spike 211 showed the cost share rising monotonically with steps. It is also unclear whether Adam's per-coordinate normalisation matters. Adam amplifies small gradients on inert inputs, while plain gradient descent does not.

## Design

- **Training.** Spike 139's recipe (tanh, width 8, uncentred output, output scale 0.5, Spike 139's 200 tasks, 10 seeds per task), with weight decay 0.
- **Cells:**
  - Adam (lr 0.03) for 100, 300, 1000 and 3000 steps. The 3000-step cell replicates Spike 356's wd = 0 cell on new seeds.
  - Plain full-batch GD (lr 1.0) for 3000 and 10000 steps.
- **Fit.** TV law with Spike 352's width-8 prior (`spike354` functions, imported unchanged). The quantity read is the extra θ_nv.
- **Check before registration** (not a test cell): GD for 1000 steps on 20 tasks × 10 seeds takes 0.8 s, all fitted.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H357.1 | The razor builds up with training time (Adam) | Spearman ρ(steps, θ_nv extra) ≥ 0.8 over 100…3000 steps | ρ ≤ 0 |
| H357.2 | The razor does not need Adam | θ_nv extra (GD, 3000 steps) ≥ 1.5 | ≤ 0.5 |
| H357.3 | Adam 3000 at wd = 0 replicates Spike 356 | \|θ_nv extra − 2.29\| ≤ 0.6 | otherwise |

H357.1 and H357.2 outcomes between the bounds are NEITHER. Cells where few nets fit (at 100 steps) are reported with their fit rate. Only fitted nets enter the counts.

## Results

(to be filled after the run)
