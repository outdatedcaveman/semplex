# Spike 322: the parity-gap effect on learning, with real-weight width and live width controlled (leap L3)

**Date:** 2026-12-28 · **Status:** answered (HELD ×2) · **Follows:** Spike 319 (P500; confounded for the weight-2 class).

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

Run 2026-12-28 (`experiments/results/spike322.json`; raw `spike322_u2.json`, `spike322_u4.json`). All 1,152 runs converged.

| u | stratified ratio (parity gap / matched) | permutation p | mean live width A / N |
|---|---|---|---|
| 2 | **1.32** | 0.0055 | 2.33 / 2.64 |
| 4 | **1.27** | 0.0065 | 2.34 / 2.65 |

| ID | Verdict | Measured |
|---|---|---|
| H322.1 | **HELD** | 1.32 ≥ 1.15, p = 0.0055 < 0.01 |
| H322.2 | **HELD** | 1.27 ≥ 1.10 |

**Reading.**
- With popcount, real-weight width and live width all controlled, gradient descent keeps about 30% more weight on irrelevant inputs for parity-gap tasks, at both u = 2 and u = 4.
- The threshold model's inert spectrum, an arithmetic property invisible to every size measure, predicts a measurable difference in what smooth networks learn. That is L3's learnability claim, now with the Spike 319 confound removed.

**Caveats.**
- The pre-registered permutation shuffles runs, not tasks. With 3 seeds per task the runs are not independent. A task-level permutation run afterwards (labels shuffled per task, 2,000 shuffles; not a verdict) gives p = 0.0075 (u = 2) and 0.0050 (u = 4), so the conclusion does not rest on the run-level p.
- Parity-gap tasks still end with fewer live units on average (2.33 against 2.64). Stratification controls for this, but strata with fewer than 5 runs per group are dropped.
- One architecture and one learning rate.
