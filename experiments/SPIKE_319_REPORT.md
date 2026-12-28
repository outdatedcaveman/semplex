# Spike 319: do inert-absorbing tasks let gradient descent keep more weight on irrelevant inputs? (leap L3)

**Date:** 2026-12-28 · **Status:** pre-registered (no counted run yet) · **Follows:** Spikes 311, 313 (P493, P497), Spike 308 (training procedure).

## Question

L3 conjectures that the inert spectrum, which separates tasks of equal minimal width, also predicts learnability. In the threshold model, the 160 absorbing four-input tasks (96 parity-gap, 64 weight-2) are exactly the three-neuron tasks for which some minimal network carries non-zero inert weights at no cost. If that "gauge" freedom survives in smooth networks, gradient descent on an absorbing task should be pushed less to remove weight from irrelevant inputs. **Prediction:** after training with u = 2 irrelevant inputs, live units keep a larger inert-to-relevant weight ratio on absorbing tasks than on matched non-absorbing three-neuron tasks.

## Setup

- **Training.** Spike 308's procedure, unchanged: width-8 tanh networks, full-batch GD on squared error, lr 0.05, 30,000 steps, init N(0, 0.05²), λ = 0, inputs ±1, m = 4, u = 2 (64 rows).
- **Tasks.** All 160 absorbing tasks. Each is matched to a non-absorbing three-neuron task (from Spike 302's list of 39,552) with the same number of true rows, drawn with seed 319 without replacement. Two training seeds per task (640 runs).
- **Measure.** For each converged run: the median over live units (ablation-to-mean liveness, as in Spike 308) of ‖inert weights‖ / ‖relevant weights‖ at the end of training. Compared across the two groups by a one-sided Mann–Whitney test on per-task means over seeds.
- **Script.** `python -m experiments.spike319 run` / `analyse` → `experiments/results/spike319.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H319.1 | Absorbing tasks keep more inert weight | group median ratio absorbing / non-absorbing ≥ 1.10 and one-sided p < 0.01 | ratio ≤ 1.00 |
| H319.2 | Both absorption mechanisms show it | parity-gap and weight-2 subgroups each have median ratio ≥ 1.05 against their own matches | either subgroup has ratio ≤ 0.95 |

Otherwise NEITHER. Convergence rates and live widths are reported descriptively.

## Results

(none yet)
