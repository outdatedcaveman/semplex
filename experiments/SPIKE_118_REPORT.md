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

`experiments/results/spike118.json`: 16 automata. Fit: GRU 1.00, LSTM 1.00, tanh-RNN 0.998 (15 fitted).

| | collapse (within-state share) | last 1 letter | last 2 | last 3 | residual shared with the GRU (R²) |
|---|---|---|---|---|---|
| GRU | 0.377 | 0.532 | 0.714 | 0.800 | — |
| LSTM | 0.332 | 0.556 | 0.736 | 0.810 | **0.588** |
| tanh-RNN | 0.681 | 0.609 | 0.826 | 0.886 | 0.076 |

**Verdicts.**
- H118.1 HELD: every architecture keeps a refinement (≥ 0.33).
- H118.2 NEITHER: LSTM 0.59, tanh-RNN 0.08.
- H118.3 HELD: last letter 0.53 for the GRU.

**Reading.**
- The refinement is a **decaying history transient**. The last letter explains about half of it, the last two about 71–83%, the last three 80–89%, in every architecture. It is the trace of recent inputs fading from the state.
- The two **gated** architectures (GRU, LSTM) share the *same* transient up to a rotation (R² 0.59, close to the GRU-seed level of 0.74).
- The ungated tanh-RNN keeps a *larger* one (68% of variance within states) that is *not* shared (0.08).
- So the shared state of P233/P237 is: the minimal automaton, plus a gating-shaped history transient common to gated learners. Gating, not recurrence as such, makes the transient learner-invariant.
