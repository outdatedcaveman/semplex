# Spike 338: do the light-tailed razor coefficients predict u = 256?

**Date:** 2026-12-28 · **Status:** answered (HELD ×5) · **Follows:** Spike 336 (H336.1–3 BROKEN under a statistic that ignored a log u term; P518).

## Question

Theorem 17 predicts −log P_u = c·u log u + O(u) with c = 1 (bounded support), 0.75 (tail exp(−x⁴)) and 0.5 (Gaussian) for one threshold unit. Spike 336's registered statistic missed these values by 0.13–0.18. A post-hoc fit that includes a log u term recovered them (0.997, 0.746, 0.489). This spike tests the theoretical values out of sample.

## Design

- *Forecasts.* For each prior, fix c at its theoretical value. Fit a, b, d in L = c·u log u + a·u + b·log u + d exactly on Spike 336's frozen values at u = 32, 64, 128, and forecast L(256).
  - For Laplace, c = 0.
  - For Cauchy, use a free four-parameter fit on u = 16…128.
- *Evaluation.* Compute L(256) with Spike 336's frozen estimator (`experiments.spike336.GTable`, `log_P`, same defaults), imported unchanged.
- *Discrimination.* Changing c by 0.05 (with a, b, d refitted) moves the forecast by 2.2 nats. The tolerance 0.5 therefore resolves c to about ±0.011.
- *Calibration, on data already known.* The same theory-c procedure applied to u = 16, 32, 64 forecast u = 128 to within 0.08 (uniform), 0.08 (β = 4), 0.25 (Gaussian) and 0.002 (Laplace). The omitted terms are O(1/u), so the errors should shrink at 256.
- *Check before registration.* Quadrature refinement at u = 256: doubling every node count moves log P_256 by 9·10⁻⁵ (uniform), 0.022 (Gaussian) and 0.0016 (Cauchy). Only the differences were printed.

## Forecasts (committed before L(256) is computed)

| prior | c | forecast L(256) | held if \|L(256) − forecast\| ≤ |
|---|---|---|---|
| uniform | 1 | 1260.498 | 0.5 |
| gen. normal β = 4 | 0.75 | 1091.672 | 0.5 |
| Gaussian | 0.5 | 780.098 | 0.5 |
| Laplace | 0 | 386.415 | 0.5 |
| Cauchy | (free fit) | 23.772 | 1.0 |

## Hypotheses

| ID | Hypothesis | Held if | Broken otherwise |
|---|---|---|---|
| H338.1 | c = 1 for bounded support | uniform forecast within 0.5 | |
| H338.2 | c = 0.75 for β = 4 | within 0.5 | |
| H338.3 | c = ½ for the Gaussian | within 0.5 | |
| H338.4 | c = 0 for Laplace | within 0.5 | |
| H338.5 | Cauchy's logarithmic law extrapolates | within 1.0 | |

After the verdicts, the free four-parameter c on u = 32…256 is reported as a description; it is not a verdict.

## Results

Run 2026-12-28 (`experiments/results/spike338.json`).

| ID | prior | forecast | L(256) computed | error | Verdict |
|---|---|---|---|---|---|
| H338.1 | uniform (c = 1) | 1260.498 | 1260.463 | −0.036 | **HELD** |
| H338.2 | β = 4 (c = 0.75) | 1091.672 | 1091.604 | −0.068 | **HELD** |
| H338.3 | Gaussian (c = ½) | 780.098 | 779.811 | −0.286 | **HELD** |
| H338.4 | Laplace (c = 0) | 386.415 | 386.382 | −0.034 | **HELD** |
| H338.5 | Cauchy (free fit) | 23.772 | 23.543 | −0.229 | **HELD** |

Description, not a verdict: the free fit L = c·u log u + a·u + b·log u + d on u = 32…256 gives c = 0.9992 (uniform), 0.7485 (β = 4), 0.4935 (Gaussian), −0.0008 (Laplace) and 0.0016 (Cauchy).

**Reading.**
- The light-tailed coefficients of Theorem 17 hold out of sample. The theoretical values c = 1, ¾ and ½ forecast −log P_256 to within 0.04–0.29 nats, against about 2.2 nats per 0.05 error in c, so c is confirmed to about ±0.007.
- Spike 336's misses were the log u correction, as diagnosed. Its verdicts stand as recorded (BROKEN under the registered statistic).
- With Spike 336's heavy-tail results, every regime of Theorem 17 is now confirmed numerically for one needed unit.
