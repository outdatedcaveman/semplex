# Spike 322: the parity-gap effect on learning, with real-weight width and live width controlled (leap L3)

**Date:** 2026-12-28 · **Status:** pre-registered (no counted run yet) · **Follows:** Spike 319 (P500; confounded for the weight-2 class).

## Question

Spike 319 found that gradient descent keeps about twice as much weight on irrelevant inputs for threshold-model absorbing tasks. For the weight-2 class this was explained by real-weight networks solving those tasks with one unit. Post hoc, a smaller effect remained for the parity-gap class at equal live width. This spike tests the parity-gap class alone, with the confounds controlled in advance:
- every one of the 96 parity-gap tasks is computable by two real-weight threshold units (checked by enumerating all 1,882 four-input threshold functions and all 14 two-input threshold gates);
- each is matched to a non-absorbing three-neuron task with the same popcount *and* real-weight width 2;
- the comparison is stratified by live width.

## Setup

- **Training.** Spike 319's procedure (width-8 tanh, full-batch GD, lr 0.05, 30,000 steps, init N(0, 0.05²), λ = 0), 3 seeds per task, at u = 2 and u = 4.
- **Measure.** Per converged run, the median over live units of ‖inert‖/‖relevant‖. Statistic: within each live-width stratum holding ≥ 5 runs per group, the log ratio of group medians, averaged with weights min(n_A, n_N), then exponentiated. Permutation p-value (2,000 label shuffles, one-sided).
- **Script.** `python -m experiments.spike322 run U` (U = 2, 4) / `analyse` → `experiments/results/spike322.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H322.1 | Parity-gap tasks keep more inert weight at equal real-weight width and live width (u = 2) | stratified ratio ≥ 1.15 and p < 0.01 | ratio ≤ 1.00 |
| H322.2 | The effect persists with more irrelevant inputs (u = 4) | stratified ratio ≥ 1.10 | ratio ≤ 1.00 |

Otherwise NEITHER.

## Results

(none yet)
