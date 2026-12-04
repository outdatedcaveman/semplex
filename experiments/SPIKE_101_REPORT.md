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

`experiments/results/spike101.json`; raw outputs in `spike101_raw/`. Every split compiled with 20 verified samples, and nets fit 0.98–1.00. All guards pass, except H101.3 on credit-g: 96 mixed cells, against 100 required, so no verdict there.

| Dataset | mean cost | agree graded | agree kernel | agree occam3 | graded − kernel | graded − occam3 | ρ(p̂, q) | bal. net | bal. kernel | bal. graded |
|---|---|---|---|---|---|---|---|---|---|---|
| breast_cancer | 1.00 | 0.834 | 0.876 | 0.839 | -0.042 | -0.004 | 0.762 | 0.743 | 0.672 | 0.544 |
| wine | 2.20 | 0.938 | 0.925 | 0.897 | +0.013 | +0.040 | 0.853 | 0.857 | 0.874 | 0.847 |
| digits | 3.92 | 0.809 | 0.780 | 0.784 | +0.029 | +0.025 | 0.745 | 0.689 | 0.700 | 0.673 |
| diabetes | 3.80 | 0.762 | 0.807 | 0.710 | -0.044 | +0.052 | 0.622 | 0.709 | 0.745 | 0.620 |
| credit_g | 1.00 | 0.985 | 0.861 | 0.968 | +0.124 | +0.017 | 0.799 (guard: 96 mixed) | 0.889 | 0.757 | 0.894 |
| pima | 3.73 | 0.864 | 0.828 | 0.817 | +0.036 | +0.047 | 0.796 | 0.714 | 0.766 | 0.682 |

### Verdicts

- **H101.1 HELD, narrowly: 4 of 6** (Wine +0.013, Digits +0.029, credit-g +0.124, Pima +0.036).
  - It is broken on Breast Cancer (−0.042) and Diabetes (−0.044), the two datasets where Spike 45 also broke.
  - Wine clears its bar (+0.01) by only 0.003.
- **H101.2 HELD: 4 of 6** (Wine, Digits, Diabetes, Pima ≥ +0.02).
  - Breast Cancer is −0.004 (cost 1, where the 3-vote and the 20-vote almost coincide).
  - credit-g is +0.017.
- **H101.3 HELD: 5 of 5 datasets with a verdict** (ρ 0.62–0.85; credit-g no verdict at 96 mixed cells, ρ 0.80).

### What this means

- **The real-data failure was partly a predictor artefact.**
  - With 20 sampled minimum circuits instead of 3, the circuit majority predicts trained nets better than the kernel on 4 of 6 real datasets. This meets the closing test of gap A2 as stated.
  - The training seeds split where the circuits split on every dataset with a verdict (ρ ≥ 0.62), which extends C23 from clean synthetic targets to real data.
- **It is not uniform.** On Breast Cancer (cost 1, 3 positive cells of 28) and Diabetes, the kernel still predicts the nets better. Both are datasets where a few noisy majority cells carry the labels.
- **Exploratory, not pre-registered:** predicting the nets is not the same as nets generalising well. Against the cell labels, a single trained net is more accurate than the kernel on 2 of 6 datasets (Breast Cancer, credit-g) and less accurate on 4.
  - The theory now predicts *what nets do* on real data. It does not say nets do better than the kernel there; on these tasks they mostly do not.
- **Caveats.**
  - p̂ comes from random-objective samples, not a uniform sample of minimum circuits.
  - The tasks are 6-bit binarisations with majority-labelled cells, a coarse proxy for real data.
  - H101.1 holds at the minimum count, with one dataset near its bar. A replication on fresh splits and seeds would make it secure.
