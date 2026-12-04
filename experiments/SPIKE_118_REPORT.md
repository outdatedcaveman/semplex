# Spike 118: Is the stable history refinement a recurrent-update transient, and is it the same across GRU, LSTM and tanh-RNN?

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 113 and 116 (P237, P240: a stable, learner-shared, history-indexed refinement of the minimal automaton in GRUs). **Gaps:** A12, A11.

## Design

- **Learners.** Spike 113's saved GRU (`gru_a`). A new LSTM and a new tanh-RNN (64 units, embedding 16, linear readout), trained with Spike 109's recipe (6,000 Adam steps, lr 0.003, cosine), seeds 11,800 + 10·id (+1 for the RNN). Spike 87's 16 automata.
- **Data.** 300 sequences of length 30 after a burn-in of 5.
- **Per learner.**
  - `collapse`: within-minimal-state variance share.
  - `ctxk`: the share of the within-state residual explained by the last k letters, for k = 1, 2, 3.
- **Across learners.** Map the LSTM and the RNN into the GRU (Procrustes). `shared_gru_x` is the R² of the GRU's within-state residual predicted by the mapped residual.
- **Guards.** Only learners with fit ≥ 0.99 count. H118.1 and H118.2 need all three architectures with fitted runs.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H118.1 | Every recurrent architecture keeps a refinement | min over architectures of median collapse ≥ 0.15 | ≤ 0.05 |
| H118.2 | The refinement is shared across architectures | min over (LSTM, RNN) of median shared R² with the GRU ≥ 0.40 | max ≤ 0.10 |
| H118.3 | It is a short transient: mostly the last letter | GRU median ctx1 ≥ 0.50 | ≤ 0.20 |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
