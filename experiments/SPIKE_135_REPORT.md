# Spike 135: The reduced mechanism on real data

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- P256, P257: the reduced local residual-correlation model predicts trained nets at the seed ceiling at n = 6 and n = 8;
- P225, P254: on real data the circuit majority loses to the kernel on Breast Cancer and Diabetes, and class imbalance does not explain it.

**Gaps:** A2, A3.

## Design

- **Reused from Spike 101:** the tasks (six datasets, 40 splits), saved nets (10 seeds), graded circuit majorities and NTK.
- **Model.** Spike 132's reduced model, unchanged (5 seeds, seed 13,500 + dataset index).
- **Ceiling.** As Spike 133 (splits with ≥ 6 fitted nets).
- **Measure.** Agreement with fitted nets on held-out cells.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H135.1 | The mechanism predicts real-data nets at the seed ceiling | model / ceiling ≥ 0.98 in ≥ 5 of 6 datasets | in ≤ 2 |
| H135.2 | It explains the kernel-like datasets: on Breast Cancer and Diabetes it beats both the circuit majority and the kernel | min over the two of [model − max(graded, kernel)] ≥ +0.01 | max ≤ 0 |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
