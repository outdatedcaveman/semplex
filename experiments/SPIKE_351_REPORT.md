# Spike 351: the weight-decay depth effect at scale, and an RDZ-style dead-zone loss

**Date:** 2026-12-30 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 349 (P533: a margin-capped loss weakens the razor; weight decay is the large effect) and Spike 347 (P531: gated MLPs at scale; L1-logistic 0.922); Anselmi, arXiv:2611.38168 (the RDZ loss).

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

(to be filled after the run)
