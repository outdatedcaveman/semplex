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

`experiments/results/spike143.json` (no raw files: computed from Spike 139's frozen runs).

| measure | value |
|---|---|
| flow runs that miss the minimum | 128 of 1,000 |
| Spearman ρ, task miss rate flow vs nets | **0.768** |
| missed flow runs whose completion *is* the kernel completion | **0.039** (chance 0.091; nets 0.120) |
| tasks whose kernel completion is non-minimal | 29 of 200 |
| flow miss rate: kernel non-minimal vs minimal | 0.407 vs 0.081 (ratio **5.04**) |
| nets miss rate: kernel non-minimal vs minimal | 0.407 vs 0.068 |

**Exploratory (not pre-registered), on the 128 missed flow runs:**
- every one costs exactly one level above the minimum (`m*` + 1);
- the mean Hamming distance over held-out bits to the nearest minimum-cost completion is 1.24;
- the distance to the kernel completion is 1.71, against 2.19 for a random non-minimal completion;
- on average 40% of the trained nets on the same task pick the *identical* non-minimal completion.

### Verdicts

- **H143.1 HELD.** The flow and the nets miss on the same tasks (ρ = 0.77, bar 0.6).
- **H143.2 BROKEN.** Missed runs land on the kernel's completion in only 3.9% of cases, *below* chance (9.1%, bar ≥ 0.5). The misses are not kernel residue in the literal sense.
- **H143.3 HELD.** Tasks whose kernel completion is non-minimal are missed five times as often (0.41 vs 0.08, bar ratio 3).

### What this means

- **The kernel predicts *where* the flow misses, not *what* it picks.** When the initial kernel favours a non-minimal completion, the flow is pulled away from it. Two in five times it stops one cost level short, about one bit from a minimum-cost completion. Nets stop at the *same* wrong completion.
- So the misses are a shared, structured outcome of the dynamics, not noise. They sit between the kernel's completion and the circuit: closer to the circuit, and nearer the kernel than chance.
- **For a theorem:** "the flow's stable completions are minimum-cost" is false as an unconditional statement at n = 4. The correct form must allow the kernel to bias the endpoint. One candidate: the flow reaches a completion that is locally minimal in cost under single-bit changes, starting from the kernel's completion.
- The pre-stated reading for H143.2 broken said the misses could be "cost ties broken another way or a finer complexity". The exploratory numbers do not support ties: every miss is strictly one level higher.
