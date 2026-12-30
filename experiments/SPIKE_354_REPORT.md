# Spike 354: does "tempered prior × feature-learning razor" hold at every width?

**Date:** 2026-12-30 · **Status:** answered (HELD ×3, NEITHER ×1) · **Follows:** Spike 353 (P537: at width 8, log P_trained ≈ 1.34·log P_prior − 0.94·C − 2.94·nv, with kernel weight ≈ 0; post hoc) and Spike 352 (P536).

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

Run on 2026-12-30, from the commit pre-registering this report (5e69f52). Fit rates: width 4 0.921, widths 16 and 32 1.000. Results file: `experiments/results/spike354.json`; nets and priors in `experiments/results/spike354_raw/`.

| width | fitted runs | ll V | ll plug-in | ll T | ll TV | T | β extra | κ extra | θ_nv extra |
|---|---|---|---|---|---|---|---|---|---|
| 4 | 1842 | -2.096 | -1.855 | -1.812 | -1.694 | 1.31 | 1.33 | -0.05 | 2.62 |
| 8 | 2000 | -2.084 | -1.806 | -1.760 | -1.660 | 1.34 | 0.94 | -0.10 | 2.94 |
| 16 | 2000 | -2.076 | -1.850 | -1.829 | -1.704 | 1.19 | 1.10 | -0.09 | 3.23 |
| 32 | 2000 | -2.047 | -1.847 | -1.827 | -1.655 | 1.27 | 1.10 | -0.13 | 3.96 |

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H354.1 | **HELD** | plug-in > V at all 4 widths (by 0.20–0.28 nats/run) | all widths |
| H354.2 | **HELD** | θ_nv extra 2.62, 2.94, 3.23, 3.96 | ≥ 1.5 at all |
| H354.3 | **NEITHER** | max/min = 1.513 | held ≤ 1.5; broken > 2 |
| H354.4 | **HELD** | κ extra −0.05 to −0.13 | \|κ\| ≤ 0.3 at all |

## What this means

- **The decomposition is not a width-8 accident.** At every width:
  - the prior posterior beats the feature-only law;
  - training tempers the prior (T = 1.19–1.34) and adds about 1 nat per cost unit;
  - the kernel term is fully inside the prior.
- **The feature-learning razor grows with width**, monotonically: 2.62, 2.94, 3.23, 3.96 nats per essential variable. It just misses the stability bar (1.51 against 1.5).
  - So wider nets, at this fixed output scale, add a *stronger* essential-variable razor on top of their prior.
  - That is the opposite of the lazy-regime expectation, in which wider nets approach the kernel. Here the output scale is fixed at 0.5, not scaled by 1/√width, so wider nets are *less* lazy (larger initial output variance).
- **Best description at each width:** TV, at −1.66 to −1.70 nats/run.


## Correction (2026-12-30, after the verdicts; verdicts unchanged)

The reading above says wider nets at fixed output scale 0.5 are "*less* lazy (larger initial output variance)". **That is backwards.** With a fixed per-unit output scale, the initial output variance grows ∝ width. That makes wider nets *lazier*, which is the Chizat–Bach output-scale effect.

Since laziness lowers θ_nv (Spike 350, P532), the growth of θ_nv with width found here cannot be a laziness effect. If anything, it is a width effect that overcomes the extra laziness. Spike 359 separates the two by normalising the output scale (0.5·√(8/width)).
