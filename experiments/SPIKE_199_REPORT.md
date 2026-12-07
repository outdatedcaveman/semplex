# Spike 199: Flow-driven active learning at n = 8, where flow and kernel diverge

**Date:** 2026-12-07 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 196 (P326: at n = 6, flow-disagreement queries beat random labels by +0.039 but tie kernel-uncertainty queries) and Spike 194 (P321: at n = 8 the kernel predicts trained nets much worse than the circuit share, MAE 0.14 vs 0.06). **Front:** applications, F2. **Gaps:** F2.

## Why this test

At n = 6 the kernel and the flow mostly agree on which inputs are uncertain, so the theory had nothing to add. At n = 8 the kernel is a poor model of what nets do (P321). Kernel uncertainty should then mis-target queries, while the flow's disagreement tracks the nets' actual indecision. If the theory has practical value for data collection, it should show here.

## Design

Spike 196's design with these changes:
- **Tasks.** The target functions of Spike 50's n8_s96 cell, first 60.
- **Start set.** 64 of 256 inputs labelled (random, seed 19,900).
- **Budget.** 16 more labels.
- **Flow.** 9 runs (seed 19,910 + i).
- **Nets.** 10 tanh width-8 nets (Spike 36's recipe, seed 19,950), scored against the true function on the 176 unlabelled inputs.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H199.1 | Flow-chosen labels beat random labels at n = 8 | mean acc gain ≥ +0.02 | ≤ 0 |
| H199.2 | …and beat kernel-uncertainty labels | mean acc gain ≥ +0.01 | ≤ 0 |

Anything else is *neither*.

## Commands

```
python -m experiments.spike199 run
python -m experiments.spike199 analyse
```
