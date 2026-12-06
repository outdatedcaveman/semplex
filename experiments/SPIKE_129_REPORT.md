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

`experiments/results/spike129.json`.

| dataset | graded − kernel, unweighted (Spike 101) | class-balanced | fit |
|---|---|---|---|
| breast_cancer | -0.042 | -0.064 | 1.000 |
| wine | +0.013 | +0.018 | 1.000 |
| digits | +0.029 | +0.023 | 1.000 |
| diabetes | -0.044 | -0.042 | 0.980 |
| credit_g | +0.124 | +0.124 | 1.000 |
| pima | +0.036 | +0.037 | 0.968 |

### Verdicts

- **H129.1 BROKEN:** Breast Cancer −0.064, worse than before.
- **H129.2 BROKEN:** Diabetes −0.042.
- **H129.3 NEITHER:** 4 of 6, as before.

### Reading

- **Class imbalance does not explain why Breast Cancer and Diabetes nets stay kernel-like.** Balancing the loss leaves every dataset where it was, and pushes Breast Cancer further toward the kernel.
- The account must lie in the *structure* of those two tasks. In light of the mechanism (P247–P253), a candidate is that the residual-driven local-correlation flow finds no strongly label-correlated hyperplane in their cells, so the kernel phase is never left decisively.
- Next: measure the early kernel adaptation (Spike 123's eNTK test) on the six datasets, and test whether its size orders them by graded − kernel.
