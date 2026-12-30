# Spike 359: the width trend of the feature-learning razor at fixed laziness

**Date:** 2026-12-30 · **Status:** answered (HELD ×1, NEITHER ×1) · **Follows:** Spike 354 (P541: θ_nv extra grows with width, 2.62 → 3.96, at a fixed output scale of 0.5; see the correction appended to its report).

## Question

In Spike 354, wider nets also had larger initial output variance, which made them lazier. Laziness lowers θ_nv (P532). So the width trend there is width *minus* a laziness penalty.

Normalising the output scale to 0.5·√(8/width) keeps the initial output variance at its width-8 value. This spike asks:
- whether the razor is then width-stable (the learner-property reading of P345/P532);
- or whether it still grows with width.

## Design

- **Training.** Spike 139's recipe (`spike36.train`) at widths 4, 16 and 32, with output scale 0.5·√(8/width); width 8 is Spike 139's own nets. 200 tasks, 10 seeds per task.
- **Priors.** Spike 354's priors per width. The prior over functions does not depend on the output scale, because the sign of a scaled output is the same.
- **Fit.** TV law, plug-in prior and V, with `spike354` functions imported unchanged.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H359.1 | At fixed laziness the feature-learning razor is width-stable | max/min θ_nv extra over widths 4, 8, 16, 32 ≤ 1.25 | > 1.5 |
| H359.2 | The decomposition holds at every width | plug-in > V and \|κ extra\| ≤ 0.3 at all widths | otherwise |

H359.1 outcomes between the bounds are NEITHER. Also reported: Spearman ρ(width, θ_nv extra).

## Results

Run on 2026-12-30, from the commit pre-registering this report (430aa65). Fit rates: width 4 0.941, widths 16 and 32 1.000. Results file: `experiments/results/spike359.json`.

| width | ll V | ll plug-in | ll TV | T | β extra | κ extra | θ_nv extra (scale 0.5·√(8/w)) | θ_nv extra (Spike 354, scale 0.5) |
|---|---|---|---|---|---|---|---|---|
| 4 | -2.109 | -1.846 | -1.706 | 1.36 | 1.08 | -0.01 | **2.57** | 2.62 |
| 8 | -2.084 | -1.806 | -1.660 | 1.34 | 0.94 | -0.10 | **2.94** | 2.94 |
| 16 | -2.094 | -1.863 | -1.723 | 1.18 | 1.08 | -0.11 | **3.22** | 3.23 |
| 32 | -2.070 | -1.837 | -1.660 | 1.28 | 1.11 | -0.14 | **3.59** | 3.96 |

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H359.1 | **NEITHER** | max/min = 1.396; ρ(width, θ) = 1.00 | held ≤ 1.25; broken > 1.5 |
| H359.2 | **HELD** | plug-in > V and \|κ\| ≤ 0.14 at all widths | all widths |

## What this means

- **Width itself strengthens the post-fit razor.** With the initial output variance held at its width-8 value, θ_nv extra still rises monotonically: 2.57, 2.94, 3.22, 3.59.
  - The trend is a little flatter than at fixed output scale (Spike 354: 2.62 → 3.96). So the extra laziness of wide nets at fixed scale did not hide a stronger trend. If anything, the fixed-scale runs carried extra razor too.
  - This contradicts the reading that the razor is a width-free learner property (H359.1 NEITHER, ratio 1.40).
- **The decomposition is robust.** Plug-in prior beats V at all widths. The kernel term is inside the prior (κ extra ≈ 0 to −0.14). T is 1.18–1.36 and β extra is 0.94–1.11 nats per cost unit, with no width trend in either.
- **So the width dependence is specific to the essential-variable term.** This fits Spike 358's picture: more hidden units give more directions for the post-fit realignment that drops inputs.

