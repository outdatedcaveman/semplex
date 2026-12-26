# Spike 272: is the soft extension's β-family a straight path between two spectral points? (follows Spike 269)

**Date:** 2026-12-26 · **Status:** pre-registered (this commit, before any analysis of the spike's quantities) · **Follows:** Spike 269 (P409) · **Programme:** `research/SPECTRAL_PROGRAM.md`, bridge B4.

## Question

The spectral programme reads the learner's selection law as living on a family between two spectral points of the parameter semiring:
- **counting:** β = 0, the Laplace measure of the realising cone;
- **the tropical point:** β → ∞, the path-norm LP.

Spike 269 already answered the learner-level half. No intermediate β beats both ends on held-out learner shifts (H269.1 broken): ReLU learners sit at the tropical end, and the tanh continuous dictionary carries no information. This spike tests the bridge's *geometric* claim on the same frozen samples. Is the β-family a log-linear (geodesic) path between its ends, and is its β = 4 end already governed by the tropical point?

## Data (frozen, no new sampling)

`experiments/results/spike269_raw/samples.json`:
- 284 tables × 2 dictionaries (tanh, ReLU) × β ∈ {0, 0.25, 0.5, 1, 2, 4};
- per table, up_β = P[z₀ ≥ β] and dn_β = P[z₀ ≤ −β], which are proportional to Z_β(t+1) and Z_β(t);
- lp = LP(t) and lp1 = LP(t+1), path norms at margin 1.

p_β = up_β / (up_β + dn_β). Counts resolve 1/6000 (150 kept sweeps × 40 chains); up and dn are clipped below at 1/6000 before taking logs.

## Predictors of the intermediate values (β ∈ {0.25, 0.5, 1, 2}, s = β/4)

- **Geodesic (log-linear) path:** up_β ≈ up₀^{1−s}·up₄^{s} and dn_β ≈ dn₀^{1−s}·dn₄^{s}, so p̂_β = ûp/(ûp + d̂n). This is the straight line between the two end-points in log coordinates: the spectral path.
- **Linear baseline:** p̂_β = (1−s)·p₀ + s·p₄.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H272.1 | The β-family is a geodesic between its ends | In both arms, the geodesic's MAE against the sampled p_β, over all tables and the four intermediate β, is at most the linear baseline's MAE − 0.005 | In both arms the geodesic's MAE is above the baseline's |
| H272.2 | The β = 4 end is governed by the tropical point | In both arms, Spearman ρ(logit p₄, lp − lp1) ≥ 0.8 | In either arm ρ < 0.5 |

Anything between the bounds is NEITHER. Each arm's mixing noise, the half_gap mean recorded by Spike 269, is reported next to the MAEs. If the geodesic's MAE in an arm is at or below that arm's noise, this is noted as "within sampling noise".

**What a verdict means for B4.** If H272.1 holds, the counting–tropical family behaves like a straight spectral path even though learners do not sit inside it. If H272.1 breaks, B4's path picture is wrong in geometry as well as in learner behaviour. H272.2 checks that the end called "tropical" is the tropical point on these tables, which the programme assumes.

## Results

(to be filled after the run)
