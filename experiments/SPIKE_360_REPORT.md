# Spike 360: is depth 3's shortfall an optimisation limit?

**Date:** 2026-12-30 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 355 (P542: tuned depth 3 trails depth 2, 0.857 against 0.921) and Spike 351 (depth 3 training accuracy 0.89–0.98 at 8000 steps).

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

(to be filled after the run)
