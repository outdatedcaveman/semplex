# Spike 342 (training front, basin switch): does gradient descent follow the razor law's depth pattern?

**Date:** 2026-12-28 · **Status:** answered (HELD ×3) · **Follows:** Spike 341 (Bayesian, depth); Propositions 19 and 21 in `research/RAZOR_LAW.md`.

*Basin switch (rule 6).* Spikes 336–341 were prior-volume computations. This spike moves to the training-dynamics front: does plain gradient descent, not posterior sampling, show the same pattern? Diagonal depth should help and dense depth should not.

## Background

Implicit-bias theory for separable data and infinite training time (Gunasekar et al., arXiv:1806.00468) says: fully connected linear networks converge to the hard-margin SVM "regardless of depth"; convolutional (diagonal-in-frequency) ones converge to an ℓ_{2/L}-related predictor. The question here is finite-time training from standard initialisation on real data, compared with the Bayesian volume predictions.

## Design

- Spike 337/341 data: breast-cancer, 60 training points, the same 6 splits and noise features, u ∈ {0, 300}.
- Logistic loss, full-batch gradient descent, learning rate 0.05, 4000 steps, no weight decay. 5 N(0,1) initialisations per split.
- Models:
  - depth 1: θ = w;
  - diagonal depth 2 and 3: θ_j = ∏_l w_{jl};
  - dense depth 2: θ = Wᵀa with width 8, a scaled by 1/√8.
- Measured at the end: noise share of ‖θ‖² and test accuracy.
- Sanity check before registration (not a test cell): one diagonal-3 and one dense-2 run at u = 30 are finite and stable, 0.14 s each.

## Hypotheses (u = 300)

| ID | Hypothesis | Held if | Broken otherwise |
|---|---|---|---|
| H342.1 | GD: diagonal depth puts less weight on noise | noise share depth1 > diag2 > diag3 | |
| H342.2 | GD: diagonal depth generalises better | accuracy diag3 > diag2 > depth1 | |
| H342.3 | GD: dense depth does nothing (Proposition 21) | \|share(dense2) − share(depth1)\| ≤ 0.05 and \|acc difference\| ≤ 0.01 | |

## Results

Run 2026-12-28 (`experiments/results/spike342.json`; 30 runs per cell).

| model | acc u = 0 | acc u = 300 | noise share u = 300 |
|---|---|---|---|
| depth 1 | 0.957 | 0.679 | 0.878 |
| diagonal 2 | 0.958 | 0.700 | 0.814 |
| diagonal 3 | 0.953 | 0.725 | 0.717 |
| dense 2 (width 8) | 0.953 | 0.681 | 0.883 |

| ID | Verdict | Measured |
|---|---|---|
| H342.1 | **HELD** | 0.878 > 0.814 > 0.717 |
| H342.2 | **HELD** | 0.725 > 0.700 > 0.679 |
| H342.3 | **HELD** | dense − depth1: share +0.005, accuracy +0.002 |

**Reading.**
- Gradient descent shows the same pattern as the Bayesian posterior (Spike 341) and as the volume theory. Diagonal depth makes training put less weight on irrelevant features and generalise better. Dense depth does nothing, as rotation invariance (Proposition 21) predicts.
- *Caveat.* Without weight decay, gradient descent on 60 points only moves θ within the span of the training data, at least for depth 1. Components of the initialisation outside that span persist. So at finite time the result reflects the initial law (the prior) plus a data correction, which is why the absolute accuracies at u = 300 (0.68–0.72) are far below the posterior's (0.90–0.93).
- In this regime, "training follows volume" is close to "training inherits its initialisation's geometry". The spike does not separate the two. A weight-decay or long-training variant would.
