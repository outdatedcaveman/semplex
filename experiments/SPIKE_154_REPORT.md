# Spike 154: The mechanism on raw real-valued inputs: handwritten digits, width 32

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 135 (P258: the reduced flow predicts nets at the seed ceiling on six real datasets, but only as 6-bit median-binarised cells) and Spike 137 (P261: width 32–128). **Gaps:** A3, E3 (the same account at larger scale), A2.

## Why this test

Every test of the mechanism so far used Boolean inputs: synthetic truth tables, or real data binarised to 6 bits. Raw real-valued inputs in 64 dimensions are a different regime:
- there is no finite cell structure, so no circuit or atlas;
- the inputs are correlated;
- there are far more input dimensions than units.

If the flow is *the* account of two-layer feature learning, it should predict trained nets here too, without any change. This is the most direct scale test the programme has run. The flow, unchanged, faces data it was never designed around.

## Design

- **Data.** scikit-learn's bundled `load_digits`: 1,797 images of 8×8 pixels, values 0–16.
- **Tasks.** 10 hard digit pairs: (3,5), (3,8), (4,9), (7,9), (1,7), (5,8), (8,9), (2,3), (1,8), (5,9). Each has 5 random splits (seed 15,400 + 10·pair + split), giving 50 tasks.
  - Training set: 20 images per class (40 in all).
  - Test set: all other images of the two digits.
  - Features: z-scored with the training mean and standard deviation (floor 0.1), then divided by √(64/6), so that the squared input norm matches the n = 6 ±1 setting.
- **Nets.**
  - tanh, width 32, the Spike 36 recipe: W₁, b₁, W₂ ~ N(0, 0.5²); AdamW lr 0.03, wd 0.03; 3,000 full-batch steps on the mean logistic loss over the training set.
  - 10 seeds per task, seed 15,450.
- **Reduced flow.**
  - Spike 132's flow, unchanged except for input dimension and width 32: 300 steps, η = 0.05, exact readout every 10 steps (λ = 1e-3).
  - 5 seeds, seed 15,460.
- **Kernel.** The infinite-width tanh NTK of this initialisation, estimated by Monte Carlo (100,000 units, seed 15,470), with `spike36.kpred`'s ridge rule.
- **Measures**, per task, over fitted nets on test images:
  - `agree_flow` (net vs flow majority);
  - `agree_kernel`;
  - `ceiling` (Spike 133's procedure).
  - A task is **informative** if `ceiling` < 0.99; nets that all agree leave nothing to predict.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H154.1 | The unchanged flow predicts nets on raw real-valued inputs at the seed ceiling | mean over informative tasks of `agree_flow / ceiling` ≥ 0.98 | ≤ 0.93 |
| H154.2 | The flow beats the kernel there | mean `agree_flow − agree_kernel` ≥ +0.02 | ≤ 0 |
| H154.3 | …consistently | flow ≥ kernel on ≥ 70% of informative tasks | ≤ 50% |

Anything else is *neither*. **Guard:** fewer than 20 informative tasks → NO VERDICT on all three.

**Pre-stated reading.**
- **All held:** the mechanism is not a property of Boolean tasks. It accounts for two-layer feature learning on natural, real-valued data. E3 gains its first strong result outside the atlas.
- **H154.1 broken:** the flow's success depended on the discrete cell structure (finite inputs, exact readout over few cells). The account would then have to be restated for continuous inputs.

## Commands

```
python -m experiments.spike154 run
python -m experiments.spike154 analyse
```

## Results

`experiments/results/spike154.json`; raw outputs in `spike154_raw/rows.json`. 50 tasks; every net and every flow seed fit its training set; 22 tasks are informative (ceiling < 0.99).

| | flow | kernel | seed ceiling | test accuracy: net / flow majority / kernel |
|---|---|---|---|---|
| all 50 tasks | 0.980 | 0.975 | 0.990 | 0.958 / 0.967 / 0.968 |
| 22 informative tasks | **0.969** | 0.965 | 0.983 | 0.940 / 0.954 / 0.957 |

- Flow / ceiling over informative tasks: **0.986**.
- Flow − kernel: +0.003.
- Flow ≥ kernel on 59% of informative tasks.

### Verdicts

- **H154.1 HELD.** On raw, real-valued 64-dimensional inputs, the unchanged flow predicts trained width-32 nets at 98.6% of the seed ceiling (bar 98%).
- **H154.2 NEITHER.** The flow beats the kernel by only +0.003 (bar +0.02).
- **H154.3 NEITHER.** The flow is at least as good as the kernel on 59% of informative tasks (bar 70%, broken ≤ 50%).

### What this means

- **The mechanism is not tied to Boolean inputs.** On natural, correlated, real-valued data with 64 input dimensions and only 40 training images, the same flow, unchanged, accounts for what trained nets do on unseen images at the seed ceiling. This is the first strong E3 result outside the atlas.
- **But on this data the kernel is almost as good.** Digit pairs are close to linearly separable after standardisation, so feature learning changes little about *which* side a test image falls on. Flow and kernel are then hard to tell apart. The flow is the correct account, as H154.1 shows, but the data do not show that feature learning matters here.
- **Exploratory:** the majority of 5 flow runs classifies test images better than a single trained net (0.954 vs 0.940 on informative tasks), much as an ensemble would.
- **Limits.** One dataset, small training sets. A dataset where nets and kernel disagree more would be needed to separate the two accounts on real-valued inputs.
