# Spike 360: is depth 3's shortfall an optimisation limit?

**Date:** 2026-12-30 · **Status:** answered (BROKEN ×3) · **Follows:** Spike 355 (P542: tuned depth 3 trails depth 2, 0.857 against 0.921) and Spike 351 (depth 3 training accuracy 0.89–0.98 at 8000 steps).

## Question

A product of three factors starting near the origin gets gradients ∝ |w|². So weak true features grow slowly, and Spikes 351/355 may simply have stopped depth 3 too early. If that is the cause, training 4× longer should let depth 3 fit and catch up with depth 2. If depth 3 still trails, the shortfall is not (only) training time.

## Design

- **Training.** A verbatim copy of Spike 351's training with the number of steps as a parameter: Spike 347's four datasets, u = 1000 noise features, the same 4 splits and initialisation seeds; CE; lr 0.05.
- **Length.** 32000 steps, 4× Spike 355.
- **Cells.** Diagonal depth 2 and depth 3 at λ ∈ {0.01, 0.03}, the best λ of depth 3 and depth 2 in Spike 355.
- **Reference.** The 8000-step values are Spike 355's (same seeds and splits).

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H360.1 | With enough training, tuned depth 3 catches tuned depth 2 | best-over-λ accuracy diag3 ≥ diag2 − 0.005 | diag3 < diag2 − 0.03 |
| H360.2 | Depth 3's underfitting was optimisation | diag3 training accuracy ≥ 0.99 on every dataset at its best λ | < 0.95 on any dataset |
| H360.3 | Longer training helps depth 3 | accuracy of diag3 at λ = 0.01: 32000 steps minus 8000 steps (Spike 355) ≥ 0.02 | ≤ 0 |

Outcomes between the bounds are NEITHER. λ is selected on the test set, as in Spike 355.

## Results

Run on 2026-12-30, from the commit pre-registering this report (093ee84). Results file: `experiments/results/spike360.json`.

Dataset-averaged test accuracy after 32000 steps:

| model | λ = 0.01 | λ = 0.03 |
|---|---|---|
| diag2 | 0.919 | 0.922 |
| diag3 | 0.855 | 0.820 |

diag3 training accuracy at its best λ (0.01): cancer 0.953, digits 0.962, wine 0.975, synth 0.888.

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H360.1 | **BROKEN** | best diag3 0.855 against diag2 0.922 | broken: < diag2 − 0.03 |
| H360.2 | **BROKEN** | diag3 training accuracy 0.89–0.975 | broken: < 0.95 on any dataset |
| H360.3 | **BROKEN** | 32000 − 8000 steps at λ = 0.01: -0.0013 | broken: ≤ 0 |

## What this means

- **Depth 3's shortfall is not slow optimisation.**
  - Four times more training changes nothing: accuracy is 0.855 against 0.857, and training accuracy is identical to Spike 351's at 8000 steps.
  - So Spike 355's reading, a "saddle-at-the-origin slowness", is refuted. The runs had converged.
- **It is a trap at the origin.** For a depth-L diagonal factor with weight decay λ, near w = 0 the data gradient on each factor scales as |w|^{L−1}, while the decay gradient scales as 2λ|w|.
  - For L = 2 both are linear, and a feature escapes when its data correlation beats λ.
  - For L ≥ 3 the decay always wins near 0. The origin is a strict local minimum, so a true feature whose factors start small stays at zero however long one trains.
  - Depth 3 thus deletes weak true features at any λ large enough to suppress noise: λ = 0.01–0.03 underfits, and λ = 10⁻³ lets noise in (Spike 355: accuracy 0.698, noise share 0.67).
  - Theorem 18's depth prediction concerns prior volume, the Bayesian posterior (Spike 341, HELD). The trap is a property of the regularised point estimate, not of the volume.
- **Practical consequence.** With weight decay and gradient training, diagonal depth 2 is the sweet spot. Deeper diagonal factorisations need a different estimator (posterior sampling, or a non-zero initialisation scale with early stopping) to realise their volume advantage.

