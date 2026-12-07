# Spike 194: Does the minimum-circuit share predict what trained seeds do, input by input? (A4)

**Date:** 2026-12-07 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 50 (P174: the circuit share p(x) and the seed share q(x) correlate, Spearman 0.76–0.79) and Spike 179 (P311). **Gaps:** A4 (E1).

## Why this test

A4's closing criterion asks for more than correlation: *p̂ predicts q(x) with mean absolute error ≤ 0.10 over held-out inputs at n = 8 and 10, beating every kernel-based predictor of q*. Spike 50 computed p and trained the nets, but never measured this error. This spike measures it once, on stored data, with the comparison fixed here in advance.

## Design

- **Data.** Spike 50's three cells (n8_s64, n8_s96, n10_s80), with 100 tasks each.
  - p(x) is the share of sampled minimum circuits outputting 1.
  - q(x) is the share of fitted seeds (10 per task, tanh, width 8) outputting 1.
  - Only held-out inputs count, on tasks with ≥ 5 fitted seeds and ≥ 1 sampled circuit.
- **Predictors.**
  1. **p_circuit:** p(x), uncalibrated.
  2. **kernel_sign:** 1 if the analytic tanh-NTK ridge prediction is positive.
  3. **kernel_calibrated:** σ(a·margin + b), where margin is the kernel's real-valued prediction. a and b minimise MAE to q on the *first half* of tasks.
- **Evaluation.** All predictors are scored on the *second half* of tasks only. The n = 10 NTK uses 100,000 Monte-Carlo samples (memory); n = 8 uses 400,000, as in Spike 36.

## Hypothesis and kill criterion

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H194.1 | The circuit share predicts the seed share (A4's criterion) | in all 3 cells, MAE(p) ≤ 0.10 and below both kernel predictors | kernel ≤ p in ≥ 2 cells, or MAE(p) ≥ 0.20 in any cell |

Anything else is *neither*. **A4 closes** if H194.1 holds.

## Command

```
python -m experiments.spike194 run
```
