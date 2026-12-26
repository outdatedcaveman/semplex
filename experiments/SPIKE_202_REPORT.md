# Spike 202: Flow-driven active learning on real data at n = 8

**Date:** 2026-12-09 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 199 and 200 (P327: at n = 8 synthetic, flow-disagreement queries beat kernel uncertainty by +0.011; P329: on real data binarised to n = 6, they tie). **Front:** applications, F2 (closing criterion: a theory-derived step beats the standard alternative, including on real data). **Gaps:** F2.

## Why this test

The flow's advantage appeared only where the kernel mis-models trained nets (n = 8). On real data at n = 6 both rules tie. Binarising the same six datasets onto 8 bits creates the regime where the advantage appeared on synthetic tasks: more cells, sparser labels, and a kernel that is a poorer model of the nets.

## Design

Spike 200's rules unchanged except:
- **Encoding.** Spike 45/101's construction with n = 8: the top 8 features by |correlation with y|, each split at its median, with each cell labelled by its majority.
- **Start set.** 30% of observed cells, both classes present.
- **Budget.** max(4, 10% of observed cells) per task.
- **Repetitions.** 10 per dataset (seed 20,200).
- **Flow.** 9 runs (seed 20,210 + job).
- **Nets.** 10 tanh width-8 nets per task (Spike 36's recipe, seed 20,250), scored on the observed cells still unlabelled.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H202.1 | On real data at n = 8, flow queries beat kernel-uncertainty queries | mean acc gain ≥ +0.01 | ≤ 0 |
| H202.2 | …and beat random queries | mean acc gain ≥ +0.02 | ≤ 0 |

Anything else is *neither*. **F2 closes** if H202.1 holds, together with P327.

## Commands

```
python -m experiments.spike202 run
python -m experiments.spike202 analyse
```
