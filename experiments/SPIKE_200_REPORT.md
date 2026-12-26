# Spike 200: Flow-driven active learning on six real datasets

**Date:** 2026-12-08 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 199 (P327: at n = 8, querying where the flow's runs disagree beats kernel-uncertainty queries by +0.011 and random by +0.038). **Front:** applications, F2. **Gaps:** F2 (its closing criterion needs a real-data task).

## Design

- **Data.** Spike 101's six real datasets (breast cancer, wine, digits, diabetes, credit-g, Pima), binarised onto the n = 6 cube. Each dataset gives a set of observed cells, each labelled by its majority class.
- **Repetitions.** 10 per dataset (60 tasks; seed 20,000).
- **Start set.** 30% of the observed cells labelled, with both classes present.
- **Budget.** 8 more cells, chosen from the remaining observed cells by:
  - *random;*
  - *uncertainty:* the smallest |tanh-NTK ridge margin|;
  - *flow:* the highest entropy across 9 flow runs, with ties broken by margin. This is Spike 196's rule unchanged.
- **Evaluation.** 10 tanh width-8 nets per task (Spike 36's recipe, seed 20,050), scored on the observed cells still unlabelled.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H200.1 | On real data, flow queries beat kernel-uncertainty queries | mean acc gain ≥ +0.01 | ≤ 0 |
| H200.2 | …and beat random queries | mean acc gain ≥ +0.02 | ≤ 0 |

Anything else is *neither*. **F2 closes** if H200.1 holds: a theory-derived step beats the standard alternative on synthetic tasks (P327) and on real data.

## Commands

```
python -m experiments.spike200 run
python -m experiments.spike200 analyse
```

## Pre-verdict fix

The first launch crashed before producing any result: numpy integers drawn by the sampler could not shift the Python-integer bitmask. The drawn cells are now converted to Python integers. Nothing else changed.
