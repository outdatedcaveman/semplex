# Spike 143: What are the 12% non-minimal completions? Kernel residue at n = 4

**Date:** 2026-12-05 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 139 (P262: at n = 4 the flow picks a minimum-cost completion in 87% of runs, nets in 88%). **Gaps:** A3, E2.

## Why this test

Both the flow and the nets miss the minimum-cost completion in about 12% of runs. A theorem must either explain these misses or exclude them. Earlier results suggest one candidate. Training starts kernel-like and moves toward the circuit afterwards (P247, Spike 43). The flow starts from random features, whose first prediction is a kernel prediction. So a miss could be a *kernel residue*: the run keeps the completion the initial kernel predicts, when that completion is not minimum-cost.

This spike uses Spike 139's frozen runs, with no new training.

## Design

- **Data.** `experiments/results/spike139_raw/runs.json` (200 tasks; nets, 10 seeds; flow at 300 steps, 5 seeds) and the exact n = 4 costs from `cerp.atlas`.
- **Kernel completion.** `spike36.kpred(spike36.ntk(4, "tanh"), 4, f, care)`: the infinite-width tanh NTK ridge prediction, combined with the seen bits.
- **Measures.**
  - Task-level miss rates for flow and nets (share of fitted runs whose completion costs more than `m*`).
  - Among missed flow runs: `share_kernel`, the share whose completion *is* the kernel completion. Its chance level is the mean of 1/(number of non-minimal completions) over the missed runs' tasks.
  - The miss-rate ratio between tasks whose kernel completion is non-minimal and tasks whose kernel completion is minimal.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H143.1 | Flow and nets miss on the same tasks | Spearman ρ(task miss rate flow, nets) ≥ 0.6 | ≤ 0.3 |
| H143.2 | Misses are kernel residue | `share_kernel` (flow misses) ≥ 0.5 | ≤ 0.2 |
| H143.3 | A non-minimal kernel completion causes the misses | miss-rate ratio (kernel non-minimal vs minimal) ≥ 3 | ≤ 1.5 |

Anything else is *neither*. **Guard:** if fewer than 30 flow runs miss, H143.2 gets NO VERDICT.

**Pre-stated reading.**
- **All held:** a run misses the minimum exactly when the initial kernel points elsewhere and the flow does not leave it. A theorem should then be stated *relative to the kernel*: the flow selects the minimum-cost completion unless the kernel's completion is itself a stable fixed point.
- **H143.2 broken:** the misses are something else, for instance cost ties broken another way or the cost measure (neuron count) missing a finer complexity that nets track.

## Commands

```
python -m experiments.spike143 analyse
```

## Results

(to be filled after the run)
