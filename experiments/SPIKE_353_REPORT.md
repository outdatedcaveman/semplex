# Spike 353: is the trained completion law a tempered prior?

**Date:** 2026-12-30 · **Status:** answered (HELD ×1, BROKEN ×2) · **Follows:** Spike 352 (P536: the plug-in prior beats every fitted law, but trained simplicity weights are larger, with θ_nv 0.65 → 3.14 and β 1.01 → 1.73).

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

Analysed on 2026-12-30, from the commit pre-registering this report (3845140). Results file: `experiments/results/spike353.json`.

**Held-out log-likelihood per net run (nats):**

| V (Spike 348) | plug-in prior | tempered prior (T) | tempered prior + C, K, nv (TV) |
|---|---|---|---|
| -2.084 | -1.806 | -1.760 | **-1.660** |

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H353.1 | **HELD** | T = 1.419 | ≥ 1.2 |
| H353.2 | **BROKEN** | ll(T) − plug-in = 0.0466 (≥ 0.02), but ll(TV) − ll(T) = 0.0994 | broken: second difference ≥ 0.05 |
| H353.3 | **BROKEN** | θ_nv(tempered prior)/θ_nv(trained) = 0.257 (0.81 vs 3.14) | broken: < 0.5 |

**Post-hoc decomposition** (not registered). Fitting TV on all tasks gives log P_trained(g) = 1.34·log P_prior(g) − 0.94·C − 2.94·nv − (−0.10)·K + const.

## What this means

- **Training is not a uniform tempering of the prior.**
  - It does sharpen the prior (T ≈ 1.3–1.4).
  - On top of that, it adds its own simplicity penalty: about 0.9 nats per unit of threshold cost and about 2.9 nats per essential variable.
  - The added penalty is worth 0.10 nats/run held out.
- **The kernel term is a prior property.** Once log P_prior is in the model, the kernel distance's weight goes to −0.10. That is as expected: the NNGP kernel is the infinite-width limit of the same prior. So κ in the unified law (P340) measures the prior, and β and θ_nv measure what feature learning adds.
- **The best description of trained completions so far** is −1.660 nats/run: P_trained ∝ P_prior^{1.34}·exp(−0.94·C − 2.94·nv). It beats the prior alone by 0.15 and the feature-only law by 0.42.
- **Consequence for the razor programme.** The razor law describes the prior factor; the extra razor is a training-dynamics factor of comparable size. Explaining the 2.9 nats per essential variable needs a dynamics argument (feature learning), not a volume argument.
- **Caveats.** One architecture at n = 4; add-one smoothing; the decomposition is post hoc.

