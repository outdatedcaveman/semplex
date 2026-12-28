# Spike 319: do inert-absorbing tasks let gradient descent keep more weight on irrelevant inputs? (leap L3)

**Date:** 2026-12-28 · **Status:** answered (HELD ×2, with a confound stated below) · **Follows:** Spikes 311, 313 (P493, P497), Spike 308 (training procedure).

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

Run 2026-12-28 (`experiments/results/spike319.json`, raw `spike319_runs.json`). All 640 runs converged. Four runs, all weight-2, had no live unit and are excluded, as the measure requires.

| group | median inert/relevant ratio (live units) | mean live width |
|---|---|---|
| absorbing (160 tasks) | 4.48 × 10⁻⁴ | 1.82 |
| matched non-absorbing (160) | 2.18 × 10⁻⁴ | 2.75 |

| ID | Verdict | Measured |
|---|---|---|
| H319.1 | **HELD** | median ratio 2.06 (bar 1.10), one-sided p = 4.6 × 10⁻¹², AUC 0.72 |
| H319.2 | **HELD** | parity-gap 1.56, weight-2 4.09 against their own matches (bar 1.05 each) |

**Confound (found after the verdicts; it limits what the verdict means).**
- The weight-2 tasks are threshold functions with integer weights in [−2, 2]. They need three neurons only because of the unit-weight bound. A real-weight tanh network solves each with **one** live unit (live width 1.00 in all 124 analysable runs), against 2.81 for their matches. Their ratio difference compares one-unit with multi-unit solutions, so it is not evidence for the gauge mechanism.
- The parity-gap tasks are not threshold functions. Stratified by live width, their ratio over matched tasks is 1.70 (live width 2; 127 vs 72 runs), 1.20 (live width 3; 52 vs 98) and 0.82 (live width 4; 9 vs 19, few runs).

**Reading.**
- Gradient descent keeps about twice as much weight on irrelevant inputs for the tasks the threshold model marks as absorbing.
- For the weight-2 class the effect is explained by real-weight networks solving those tasks with fewer units.
- For the parity-gap class part of the effect survives stratification at live widths 2 and 3. That is weak support for L3's claim that the inert spectrum predicts something about learning beyond w*.
- A clean test needs tasks matched on real-weight minimal width as well.
