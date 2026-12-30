# Spike 357: training length and optimiser as sources of the feature-learning razor

**Date:** 2026-12-30 · **Status:** answered (HELD ×3) · **Follows:** Spike 356 (P540: 80 % of the extra essential-variable razor is present without weight decay, so it is made by the dynamics).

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

Run on 2026-12-30, from the commit pre-registering this report (6f721d4). Results file: `experiments/results/spike357.json`; nets in `experiments/results/spike357_raw/`.

| cell | fit rate | T | β extra | κ extra | θ_nv extra |
|---|---|---|---|---|---|
| adam 100 | 0.997 | 1.66 | 0.89 | 0.12 | **1.41** |
| adam 300 | 0.998 | 1.59 | 0.76 | 0.02 | **1.55** |
| adam 1000 | 0.997 | 1.49 | 0.87 | -0.02 | **2.11** |
| adam 3000 | 1.000 | 1.48 | 0.76 | -0.08 | **2.17** |
| gd 3000 | 1.000 | 1.55 | 0.62 | 0.05 | **2.57** |
| gd 10000 | 1.000 | 1.51 | 0.68 | -0.02 | **2.67** |

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H357.1 | **HELD** | ρ(steps, θ_nv) = 1.00: 1.41, 1.55, 2.11, 2.17 | ≥ 0.8 |
| H357.2 | **HELD** | GD 3000: θ_nv = 2.57 | ≥ 1.5 |
| H357.3 | **HELD** | Adam 3000: 2.17 | within 0.6 of 2.29 |

## What this means

- **The feature-learning razor builds up during training.**
  - It is already 1.4 nats per essential variable after 100 Adam steps, when nearly every net already fits (0.997), and it rises monotonically to 2.2 at 3000 steps.
  - Under plain gradient descent it continues past the fitting time: 2.57 at 3000 steps and 2.67 at 10000.
  - So after fitting, the dynamics keep moving the completion towards fewer essential variables. This is an implicit bias of CE training (margin growth on the data directions), not a property of the solution set at fitting time.
- **It does not need Adam.** Plain GD gives a stronger razor than Adam (2.57 against 2.17 at 3000 steps). Adam's coordinate normalisation, which boosts small gradients on inert inputs, weakens it a little.
- **Tempering falls with training** (T 1.66 → 1.48). Early completions are sharper versions of the prior; later the simplicity features take over.
- **Interpretation for the unified law.** P_trained ∝ P_prior^T·exp(−β·C − θ_nv(t)·nv). θ_nv(t) grows with training time and is largest for plain GD. It matches the rising cost share of Spike 211 and the laziness fade of Spike 350, where lazy training moves little.

