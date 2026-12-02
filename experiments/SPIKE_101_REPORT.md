# Spike 101: Is the real-data failure a predictor-sampling artefact? Graded consensus on six real datasets

**Date:** 2026-12-02 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 45 (Arm R: the Occam pull is broken on Breast Cancer and Diabetes; the kernel predicts the net better on 3 of 4 datasets) and Spike 50 (graded consensus C23 beats the kernel on clean synthetic targets at n = 8, 10). **Gap:** A2 (real data). This is the basin switch required by AGENTS rule 6: Spikes 84–100 were all on A12.

## Why this test

On real data, Spike 45 predicted the net with the majority vote of **3** minimum circuits, each sampled with a random objective. On clean synthetic targets, Spike 50 showed that the share p̂(x) of **20** sampled minimum circuits predicts the net better than any single circuit: the net follows the circuit majority, and seeds split where circuits split.

On the real tasks the minimum cost is low:
- Breast Cancer has cost 1 (one threshold unit).
- Wine has mean cost 2.05.

At such low costs many minimum circuits fit the seen cells. A vote of 3 is then a noisy estimate of the majority. So the real-data failure may come from the predictor rather than the theory. This spike separates the two.

## Design

- **Datasets (6).**
  - The four from Spike 45: Breast Cancer, Wine, Digits, Diabetes (scikit-learn bundled).
  - Two new noisy tabular sets from OpenML, version 1:
    - `credit-g`: y = "bad"; nominal features enter as their ordinal codes.
    - `diabetes`, i.e. Pima: y = "tested_positive".
  - The downloaded data is treated as numbers only. The SHA-256 of each X and y is recorded in the task metadata.
- **Task construction.** Spike 45's `real_function`, unchanged:
  - the 6 features with the largest |correlation| with y are binarised at their medians;
  - each observed 6-bit cell gets the majority label of its rows, and tied cells are dropped.
- **Splits.** 40 per dataset, with 75% of observed cells seen and 25% held out. Both parts must contain both labels. Seed 10,100 + dataset index; these are fresh splits, not Spike 45's.
- **Nets.** `spike36.train`: tanh, width 8, AdamW lr 0.03, wd 0.03, 3,000 steps, 10 seeds per split. Seed 10,170 + dataset index. Only nets that fit their seen cells count.
- **Kernel.** `spike36.ntk(6, "tanh")` with ridge `kpred`, as in Spike 45.
- **Minimum circuits.**
  - `netsolve.compile_partial` with |w| ≤ 4 gives the minimum cost.
  - Then 20 minimum-cost layered threshold nets are sampled with random linear objectives (`rand_obj` 0–19, 3 s each).
  - Each sample is verified on the seen cells; failures are discarded.
  - p̂(x) is the share of verified samples outputting 1. As in Spike 50, this is **not** a uniform sample of minimum circuits.
- **Predictors of each net's held-out outputs.**
  - `graded` = [p̂ > 0.5], with ties going to the kernel.
  - `occam3` = majority of the first 3 verified samples (rand_obj 0, 1, 2: Spike 45's predictor), with ties going to the kernel.
  - `kernel`.
- **Measures, per dataset.**
  - `agree_X`: agreement with the net over all (fitted net, held-out cell) pairs.
  - `rho`: Spearman ρ between p̂ and q (the share of fitted seeds outputting 1), over held-out cells with 0 < p̂ < 1.
  - Balanced accuracy of each predictor and of the net against the cell labels (exploratory).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H101.1 | Graded consensus predicts real-data nets better than the kernel (A2's closing test) | `agree_graded − agree_kernel` ≥ +0.01 in ≥ 4 of 6 datasets | ≤ 0 in ≥ 3 of 6 |
| H101.2 | The Spike 45 failure was partly a sampling artefact | `agree_graded − agree_occam3` ≥ +0.02 in ≥ 4 of 6 | ≤ 0 in ≥ 3 of 6 |
| H101.3 | Seeds split where circuits split, on real data too (C23) | `rho` ≥ 0.40 in ≥ 4 of 6 | ≤ 0.10 in ≥ 3 of 6 |

Anything else is *neither*.

**Guards.** A dataset gives no verdict, and counts against "held", if:
- fewer than 90% of splits compile with ≥ 10 verified samples;
- fewer than 90% of nets fit;
- it has fewer than 200 net–kernel disagreement points (for H101.1 and H101.2);
- or it has fewer than 100 mixed held-out cells (for H101.3).

**Pre-stated reading.**
- **H101.1 held:** the theory's own refined predictor, the circuit majority, beats the kernel on real data. A2 moves to PARTIAL, and Spike 45's verdict is re-read as a predictor artefact.
- **H101.1 broken, H101.2 held:** sampling mattered, but real-data nets are still more kernel-like than circuit-like. The minimum-circuit theory is then bounded to clean, low-noise targets, and A2 needs a different mechanism (noise; gap A8).
- **Both broken:** the Spike 45 reading stands with a stronger predictor.

## Commands

```
python -m experiments.spike101 tasks
python -m experiments.spike101 occam DATASET
python -m experiments.spike101 nets DATASET
python -m experiments.spike101 analyse
```

## Results

*(Pre-registered: nothing has been run.)*
