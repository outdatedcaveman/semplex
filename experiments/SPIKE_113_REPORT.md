# Spike 113: Do learners converge to the minimal automaton, or to a finer state set, and is the finer part shared?

**Date:** 2026-12-03 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 109 and 110 (P233: the state is transportable; P234: its metric follows the output). **Gap:** A12 (closure, C32).

## Design

- **Models.** Spike 109's two GRUs (`gru_a`, `gru_b`; same seeds and recipe) on the 16 Spike 87 automata. Their weights are saved for Spike 114.
- **Data.** Hidden states over 300 random sequences of length 30, after a burn-in of 5, labelled by the minimal-automaton state and by the last two letters.
- **Measures, per GRU.**
  - `collapse`: within-state variance / total variance. 0 means every visit to a state gives the same hidden vector, i.e. the minimal automaton exactly.
  - `ctx_share`: the share of the within-state residual explained by the last two letters (state × context means).
- **Across GRUs.** Map `gru_b` into `gru_a` (Procrustes, all points). `resid_shared_R2` is the R² of `gru_a`'s within-state residual predicted by the mapped `gru_b` residual: is the finer structure common?
- **Guard.** Both GRUs fit ≥ 0.99.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H113.1 | Learners collapse to the minimal automaton | median collapse ≤ 0.10 | ≥ 0.30 |
| H113.2 | Any finer structure is shared across learners | median resid_shared_R2 ≥ 0.30 | ≤ 0.05 |
| H113.3 | The finer structure is recent history | median ctx_share ≥ 0.50 | ≤ 0.20 |

Anything else is *neither*.

## Results

`experiments/results/spike113.json`: 16 automata, both GRUs fit 1.00.

| median | collapse (within-state variance share) | share of residual explained by the last two letters | residual shared across learners (R²) |
|---|---|---|---|
| | 0.359 | 0.708 | 0.737 |

**Verdicts.**
- H113.1 BROKEN: 0.36, far from collapse.
- H113.2 HELD: 0.74.
- H113.3 HELD: 0.71.

**Reading.**
- Learners do **not** collapse onto the minimal automaton. About a third of hidden-state variance lies *within* minimal states, and 71% of it is the last two letters, i.e. recent history.
- That finer structure is itself **shared** across learners: after the rotation, one GRU's within-state residual predicts the other's with R² 0.74.
- So the transportable object (P233) is a common state set *finer* than the minimal automaton: the minimal state plus a shared, history-indexed refinement. Recent history carries no extra predictive information about the outputs, yet learners keep it, and keep the *same* version of it.
- This refines closure (C32): the minimal automaton is present as an exact coarse-graining (P233: readouts continue correctly), but it is not the representation. The representation is a shared finer state.
