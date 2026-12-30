# Spike 359: the width trend of the feature-learning razor at fixed laziness

**Date:** 2026-12-30 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 354 (P541: θ_nv extra grows with width, 2.62 → 3.96, at a fixed output scale of 0.5; see the correction appended to its report).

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

(to be filled after the run)
