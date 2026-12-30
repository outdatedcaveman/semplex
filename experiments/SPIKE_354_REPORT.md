# Spike 354: does "tempered prior × feature-learning razor" hold at every width?

**Date:** 2026-12-30 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 353 (P537: at width 8, log P_trained ≈ 1.34·log P_prior − 0.94·C − 2.94·nv, with kernel weight ≈ 0; post hoc) and Spike 352 (P536).

## Question

Spike 353's decomposition was found post hoc, on one width. If it is a property of feature learning in this family, it should reappear at other widths, with the same signs and similar sizes:
- the prior factor carries the kernel term;
- feature learning adds a cost and essential-variable razor.

## Design

- **Training.** New training at widths 4, 16 and 32 with Spike 139's exact recipe: `spike36.train` with tanh, uncentred output, Adam, weight decay 0.03, lr 0.03, output scale 0.5, 3000 steps. Spike 139's 200 tasks, 10 seeds per task.
- **Width 8** is Spike 139's own nets.
- Spike 215's width runs cannot be used. They train a centred output g − g0, whose initialisation prior is degenerate.
- **Prior per width.** 2·10⁷ samples of that width's initialisation (W1, b1, W2 ~ N(0, 0.5²), b2 = 0), with add-one smoothing. Width 8 reuses Spike 352's prior.
- **Models** as in Spikes 348 and 353: V (−C, −K, −nv), T (T·log P_prior), TV (both), and the plug-in prior. Held-out even/odd folds; the TV coefficients are fitted on all tasks.
- **Check before registration** (not a test cell): 10 tasks × 10 seeds at width 32 train in 3.3 s, all fitted.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H354.1 | The prior beats the feature-only law at every width | held-out ll(plug-in) > ll(V) at all 4 widths | otherwise |
| H354.2 | Feature learning adds an essential-variable razor at every width | TV's θ_nv ≥ 1.5 at all 4 widths | ≤ 0.5 at any width |
| H354.3 | That razor is width-stable | max/min of TV's θ_nv over widths ≤ 1.5 | > 2 |
| H354.4 | The kernel term lives in the prior | \|TV's κ\| ≤ 0.3 at all 4 widths | otherwise |

Outcomes between the bounds are NEITHER.

## Results

(to be filled after the run)
