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

*(Pre-registered: nothing has been run.)*
