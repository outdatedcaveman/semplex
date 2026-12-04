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

`experiments/results/spike135.json`: 40 splits per dataset; every model seed fits.

| dataset | ceiling | reduced mechanism | circuit majority | NTK | model / ceiling |
|---|---|---|---|---|---|
| breast_cancer | 0.979 | **0.961** | 0.834 | 0.876 | 0.982 |
| wine | 0.975 | **0.975** | 0.938 | 0.925 | 1.000 |
| digits | 0.852 | **0.853** | 0.809 | 0.780 | 1.001 |
| diabetes | 0.868 | **0.843** | 0.762 | 0.806 | 0.972 |
| credit_g | 0.989 | **0.988** | 0.985 | 0.861 | 0.999 |
| pima | 0.896 | **0.898** | 0.864 | 0.829 | 1.002 |

### Verdicts

- **H135.1 HELD:** 5 of 6 at ≥ 0.98 of the ceiling. Diabetes is at 0.972.
- **H135.2 HELD:** margins over the better of circuit and kernel: Breast Cancer +0.085, Diabetes +0.037.

### Reading

- **On real data the mechanism predicts trained nets as well as other nets do**, on 5 of 6 datasets, and nearly so on Diabetes.
- **It explains the two datasets the circuit theory could not.** On Breast Cancer and Diabetes the nets are not "kernel-like" in any deep sense. They do what the local residual-correlation flow does, which the minimum-circuit majority approximates poorly there and the kernel only partly.
- The circuit majority is an approximation that works on clean low-cost targets. The mechanism is the account, on synthetic and real tasks alike.
