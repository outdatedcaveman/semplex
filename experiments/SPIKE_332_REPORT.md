# Spike 332: is ReLU's 7× effect in the inert weights or in the relevant weights, and is it slice gating?

**Date:** 2026-12-28 · **Status:** answered (BROKEN ×2) · **Follows:** Spikes 330, 331 (P512, P513).

## Question

The ReLU effect (P512) is a ratio, ‖inert‖/‖relevant‖, 7.1× larger on parity-gap tasks. It could come from larger inert weights, or from *smaller relevant weights* (a denominator effect), which would change its meaning entirely. Spike 331 measured inactivity over all 64 rows. The threshold model's absorption, however, happens on the task's slice {a·x = c}, so this spike also measures inactivity on the slice rows.

## Setup

- **Networks.** The same ReLU networks (Spike 330's cell, same seeds, deterministic).
- **Per live unit:** inert norm, relevant norm, inactivity over all rows, and inactivity over the slice rows (parity-gap tasks only). The slice is recovered for every one of the 96 tasks as in Spike 311.
- **Script.** `python -m experiments.spike332 run` / `analyse` → `experiments/results/spike332.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H332.1 | The effect is in the inert weights (numerator) | median per-task inert norm, A / N ≥ 1.5 | ≤ 1.0 (a pure denominator effect) |
| H332.2 | Slice gating: within parity-gap tasks, units inactive on the slice keep more inert weight | Spearman(unit ratio, slice inactivity) ≥ 0.2 | ≤ 0 |

Otherwise NEITHER. The relevant-norm ratio is reported descriptively.

## Results

Run 2026-12-28 (`experiments/results/spike332.json`, raw `spike332_runs.json`).

| ID | Verdict | Measured |
|---|---|---|
| H332.1 | **BROKEN** | median per-task inert norm A / N = 0.63 (relevant norm A / N = 1.10) |
| H332.2 | **BROKEN** | Spearman(unit ratio, slice inactivity) = -0.029 |

**Reading. This corrects P512.**
- In ReLU networks, parity-gap tasks have *smaller* inert weights than matched tasks (0.63×), with slightly larger relevant weights.
- The "7.1× more inert weight" of Spike 330 is therefore an artefact of the per-unit ratio statistic. The ratio is dominated by live units with tiny relevant norms, whose inert/relevant ratios are huge and heavy-tailed.
- There is no ReLU retention effect to explain, so slice gating has nothing to explain either.
- **This puts the same statistic in the tanh results under suspicion:** P500, P504, P509 and P512's tanh cell. Those are tested in Spike 335 with norms instead of ratios.
