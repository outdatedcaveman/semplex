# Spike 185: The flow law with a matched estimand, re-tested prospectively on fresh tasks and two widths

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 177 (P310: prospective flow predictions over-predicted the Occam-sides fraction by about 0.045 in 3 of 4 cells; task-level r = 0.93). **Gaps:** A3 (E2).

## Why this test

Spike 177 compared unlike quantities:
- **Prediction:** the *majority* completion of 5 flow runs per task.
- **Actual:** the fraction pooled over *individual* nets.

A majority vote is more Occam than its members; that is the consensus law (P173, P311). So the prediction should be too high, which is the direction observed. The correction is not a fitted calibration. It is the matched estimand: score each flow run individually, exactly as each net is scored. The flow itself (steps, step size, seeds) is unchanged.

This reason was identified after seeing Spike 177's bias. Part D, on Spike 177's existing nets, is therefore a diagnosis. Part F is the prospective test.

## Design

- **Part D (diagnosis).** Spike 177's four cells, its flow seeds and its trained nets. Recompute the flow prediction per run (5 runs per task) and compare with Spike 177's actual fractions.
- **Part F (prospective).**
  - **Cells:** compiled tasks 100–199 of Spike 36 (never used in 177) × n ∈ {5, 6} × {tanh, ReLU} × width m ∈ {16, 32}, giving 8 cells.
  - **Predictions:** per-run flow predictions (flow seed 18,500 + 10n + [relu] + m) are written by `predict` and committed before `nets` runs.
  - **Nets:** Spike 177's AdamW recipe at width m, 10 seeds per task (seed 18,550 + 10n + [relu] + m).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H185.1 | The bias was the estimand (diagnosis) | per-run \|pred − actual\| ≤ 0.03 in ≥ 3 of Spike 177's 4 cells | mean \|error\| no smaller than Spike 177's (≥ 0.036) |
| H185.2 | The flow law predicts prospectively (A3's criterion) | \|pred − actual\| ≤ 0.03 in ≥ 6 of 8 fresh cells | ≥ 0.10 in ≥ 2 cells |
| H185.3 | …task by task | pooled Pearson r ≥ 0.6 | ≤ 0.2 |

Anything else is *neither*. **A3 closes** if H185.2 and H185.3 hold: a quantitative law verified prospectively, which is E2's test.

## Commands

```
python -m experiments.spike185 diagnose
python -m experiments.spike185 predict   # commit predictions.json before nets
python -m experiments.spike185 nets
python -m experiments.spike185 analyse
```
