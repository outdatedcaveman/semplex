# Spike 129: Is Breast Cancer's kernel-likeness a class-imbalance effect?

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 101 (P225: the circuit majority beats the kernel on 4 of 6 real datasets, but not Breast Cancer at −0.042 or Diabetes at −0.044) and Spike 104 (P228: low epiplexity explains Diabetes, not Breast Cancer). **Gap:** A2.

## Why

Breast Cancer's cell task has 3 positive cells among 28. With an unweighted loss, nets may barely learn the rare class beyond the kernel-like default. A class-balanced loss tests whether the imbalance, not the data's structure, makes those nets kernel-like.

## Design

- **Tasks.** Spike 101's tasks, minimum-circuit majorities and NTK, unchanged.
- **Nets.** Retrained with a class-balanced logistic loss (each class weighs ½ on the seen cells). Otherwise the Spike 36 recipe; 10 seeds per split; seed 12,900 + dataset index.
- **Measure.** Agreement with the graded majority minus agreement with the kernel, per dataset, on fitted nets (Spike 101's measure).

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H129.1 | Imbalance explains Breast Cancer | balanced Breast Cancer graded − kernel ≥ +0.01 | ≤ −0.02 |
| H129.2 | …and Diabetes | balanced Diabetes graded − kernel ≥ +0.01 | ≤ −0.02 |
| H129.3 | With a balanced loss the circuit wins broadly | graded − kernel ≥ +0.01 in ≥ 5 of 6 datasets | ≤ 3 |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
