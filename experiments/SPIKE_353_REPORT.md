# Spike 353: is the trained completion law a tempered prior?

**Date:** 2026-12-30 · **Status:** pre-registered (this commit, before any analysis) · **Follows:** Spike 352 (P536: the plug-in prior beats every fitted law, but trained simplicity weights are larger, with θ_nv 0.65 → 3.14 and β 1.01 → 1.73).

## Question

Spike 352 suggests that trained completions follow the prior's volume landscape, sharpened. The simplest sharpening is a single tempering exponent, P_trained(g) ∝ P_prior(g)^T. This spike tests three things:
- whether T > 1;
- whether one T explains the sharpening, so that the simplicity features add little once the prior is tempered;
- whether the tempered prior reproduces the trained essential-variable weight.

## Design

- **Data.** No new sampling.
  - Spike 352's prior counts (2·10⁷ initialisation samples), with add-one smoothing.
  - Spike 348's rows: 200 tasks, 16 completions each, Spike 139's net counts.
- **Models** (log-linear over completions, exact Newton; held-out even/odd folds):

  | model | features |
  |---|---|
  | plug-in | log P_prior (T = 1, nothing fitted) |
  | T | T·log P_prior |
  | TV | T·log P_prior + (−C, −K, −nv) |
  | V | (−C, −K, −nv), as in Spike 348 |

- **T** is fitted on all tasks. The tempered prior's own log-linear weights come from fitting V to 10 pseudo-runs per task drawn from P_prior^T.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H353.1 | Training tempers the prior (T > 1) | T ≥ 1.2 | T ≤ 1 |
| H353.2 | One exponent is enough | ll(T) − ll(plug-in) ≥ 0.02 **and** ll(TV) − ll(T) ≤ 0.02 | ll(TV) − ll(T) ≥ 0.05 |
| H353.3 | The tempered prior reproduces the trained razor | θ_nv(tempered prior)/θ_nv(trained) ∈ [⅔, 1.5] | < 0.5 or > 2 |

Outcomes between the bounds are NEITHER.

## Results

(to be filled after the analysis)
