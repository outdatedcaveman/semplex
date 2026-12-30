# Spike 351: the weight-decay depth effect at scale, and an RDZ-style dead-zone loss

**Date:** 2026-12-30 · **Status:** answered (HELD ×2, BROKEN ×2) · **Follows:** Spike 349 (P533: a margin-capped loss weakens the razor; weight decay is the large effect) and Spike 347 (P531: gated MLPs at scale; L1-logistic 0.922); Anselmi, arXiv:2611.38168 (the RDZ loss).

## Question

Spike 349 found, on one dataset, that once weight decay supplies a real prior, diagonal depth sharply cuts the weight on noise features. That is the Theorem 18 / Proposition 19 depth effect.

This spike asks three things:
1. Does the effect hold on Spike 347's four datasets with 1000 noise features?
2. Does it reach the L1-logistic baseline?
3. Spike 349's mechanism says a loss that stops pushing past a margin keeps the margin small relative to the irrelevant weights. Does a dead-zone loss in the spirit of Anselmi's RDZ therefore *weaken* the razor?

## Design

- **Data.** Spike 347's four datasets (cancer, digits 3 vs 8, wine, synth), its 1000 N(0,1) noise features and its 4 splits, with the same seeds. Labels are ±1; a bias column is added.
- **Models** (linear in [1, x]): depth 1 (θ = w), diagonal depth 2 (θ_j = w_{j1}w_{j2}) and diagonal depth 3.
- **Training.** Full-batch gradient descent from N(0,1), learning rate 0.05, 8000 steps, 1 initialisation per split.
- **Cells:**
  - CE with λ = 0;
  - CE with λ = 10⁻²;
  - an RDZ-style loss with λ = 10⁻²: CE whose gradient is switched off once y·tanh(z) ≥ 0.98.
- The RDZ-style loss is an analogue of Anselmi's dead zone for a linear classifier, not his exact loss.
- **Recorded:** test accuracy and the noise share of ‖θ‖², both averaged over splits and then over datasets.
- **L1-logistic reference.** Spike 347's measured accuracy on the identical splits, 0.922. It is read from `experiments/results/spike347.json`, not re-run.
- **Check before registration** (not a test cell): one diag-3 RDZ run on digits takes 4.1 s, is finite, and reaches training accuracy 0.96.

## Hypotheses (u = 1000, dataset-averaged)

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H351.1 | With weight decay, diagonal depth helps at scale | CE, λ = 10⁻²: accuracy diag3 > diag2 > depth1 **and** noise share diag3 < diag2 < depth1 | otherwise |
| H351.2 | Weight decay is the large effect | accuracy of diag2 at λ = 10⁻² minus diag2 at λ = 0 is ≥ 0.05 | ≤ 0 |
| H351.3 | A dead-zone loss weakens the razor (P533's mechanism) | noise share RDZ > CE at λ = 10⁻² for all three models | RDZ < CE for all three |
| H351.4 | Deep diagonal + weight decay matches L1-logistic | accuracy diag3 (CE, λ = 10⁻²) ≥ 0.922 − 0.01 | < 0.922 − 0.03 |

Outcomes between the bounds are NEITHER.

## Results

Run on 2026-12-30, from the commit pre-registering this report (49d0aad). Results file: `experiments/results/spike351.json`.

Dataset-averaged results at u = 1000, over 4 splits × 4 datasets:

| model | loss | λ | test accuracy | noise share | train accuracy |
|---|---|---|---|---|---|
| depth1 | ce | 0 | 0.560 | 0.966 | 1.000 |
| depth1 | ce | 0.01 | 0.798 | 0.750 | 1.000 |
| depth1 | rdz | 0.01 | 0.796 | 0.767 | 1.000 |
| diag2 | ce | 0 | 0.572 | 0.944 | 1.000 |
| diag2 | ce | 0.01 | 0.921 | 0.081 | 0.999 |
| diag2 | rdz | 0.01 | 0.913 | 0.121 | 1.000 |
| diag3 | ce | 0 | 0.584 | 0.893 | 1.000 |
| diag3 | ce | 0.01 | 0.857 | 0.110 | 0.947 |
| diag3 | rdz | 0.01 | 0.850 | 0.111 | 0.947 |

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H351.1 | **BROKEN** | accuracy diag2 0.921 > diag3 0.857 > depth1 0.798; share diag2 0.081 < diag3 0.110 < depth1 0.750 | diag3 > diag2 > depth1 on both |
| H351.2 | **HELD** | diag2: 0.921 − 0.572 = **+0.349** | ≥ 0.05 |
| H351.3 | **HELD** (narrowly at depth 3) | share RDZ > CE: depth1 0.767 > 0.750; diag2 0.121 > 0.081; diag3 0.1107 > 0.1103 | all three |
| H351.4 | **BROKEN** | diag3 0.857 against L1-logistic 0.922 | broken: < L1 − 0.03 |

## What this means

- **Weight decay plus diagonal depth is the whole story at scale.**
  - Without weight decay, every depth is near chance with 1000 noise features (0.56–0.58).
  - With λ = 10⁻², diagonal depth 2 reaches 0.921, the same as Spike 347's tuned L1-logistic (0.922) and its two-gate MLP (0.923). That comparison is post hoc.
  - Its noise share is 0.08, against 0.75 for depth 1 with the same λ.
- **Depth 3 does not beat depth 2 at this λ (H351.1 BROKEN).** Depth 3 underfits: training accuracy is 0.96 on cancer and digits, 0.98 on wine and 0.89 on synth, against 1.00 for depth 1 and depth 2.
  - Post-hoc reading: a depth-3 factorisation is a heavier-tailed prior (β_eff = ⅔, Proposition 19), so at a fixed λ it is more sparsifying and starts deleting weak true features.
  - So the depth ordering of Spikes 341/342 needs λ tuned per depth. With one shared λ there is an optimum depth. Not registered; a λ sweep is the follow-up.
- **The dead-zone loss weakens the razor, as P533's mechanism predicts.** The effect is clear at depths 1 and 2 (+0.017, +0.040 noise share) and nil at depth 3. It also costs 0.002–0.007 accuracy. This replicates Spike 349's hinge result with a loss in the RDZ spirit, on four datasets.

