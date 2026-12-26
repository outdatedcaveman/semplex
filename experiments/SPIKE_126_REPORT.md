# Spike 126: Deriving the history refinement. Do recurrent nets encode the automaton's edge, and does the GRU's own linearised update reproduce it?

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 113, 116 and 118 (P237, P240, P244: a stable within-state refinement, mostly recent letters; shared by GRU and LSTM, not by the tanh-RNN). **Gap:** A12.

## Hypotheses in words

The recurrent update writes the *transition* into the state. If the network's response to a letter decays within about one step, the hidden vector after the step is determined by the **edge** (previous state, letter, new state), not by the new state alone. Two gated nets that both decay fast would then share the same refinement, because both encode the same edges. An ungated net with slow decay mixes longer histories idiosyncratically.

The GRU's own equations, linearised at the state centroids, should reproduce the residual:

r_t ≈ F(μ_{q_{t−1}}, x_t) − μ_{q_t} + J_{q_{t−1}, x_t} r_{t−1}.

## Design

- **Models.** Spike 113's saved GRU, and Spike 118's LSTM and tanh-RNN retrained with the same seeds (deterministic). Spike 87's 16 automata.
- **Data.** 300 sequences of length 30, burn-in 5.
- **Shares of the within-state residual explained by group means.**
  - `letter_share`: (state, last letter).
  - `edge_share`: (state, previous state, last letter).
- **GRU only:** `gru_linearised_r2`, the R² of the residual predicted by the GRU cell evaluated and linearised at the centroids (autograd Jacobian), one step from the actual previous residual.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H126.1 | Gated nets encode the edge | min(GRU, LSTM) median edge share ≥ 0.80 | ≤ 0.60 |
| H126.2 | The GRU's own linearised update derives the residual | median R² ≥ 0.70 | ≤ 0.30 |
| H126.3 | Gated nets are more edge-determined than the tanh-RNN | min(GRU, LSTM) − tanh-RNN edge share ≥ 0.10 | ≤ 0 |

Anything else is *neither*.

**Disclosure.** While debugging, `gru_linearised_r2` was run once on one automaton (id 194) with 10 sequences before this report was committed (R² 0.95). Criteria were already fixed in the draft and are unchanged.

## Results

`experiments/results/spike126.json`: 16 automata (tanh-RNN: 15 fitted).

| | share explained by (state, last letter) | by (state, previous state, last letter) |
|---|---|---|
| GRU | 0.525 | 0.650 |
| LSTM | 0.556 | 0.734 |
| tanh-RNN | 0.609 | 0.754 |

GRU linearised one-step derivation: median R² **0.907**.

**Verdicts.**
- H126.1 NEITHER: 0.65–0.73.
- H126.2 HELD.
- H126.3 BROKEN: the tanh-RNN is *more* edge-determined (0.75).

**Reading.**
- **The refinement is derived:** the GRU's own update, evaluated and linearised at the state centroids, predicts 91% of the within-state residual one step ahead. The history trace is the linear response of the recurrent update to the latest letter, propagated through its Jacobian.
- **The "edge" account is not what makes gated learners share it.** Edges explain only 65–75% in every architecture, and *more* in the tanh-RNN, whose trace is not shared (P244). What makes GRU and LSTM agree must lie in their Jacobians (decay and directions), not in which history variables they keep. Next: compare the state Jacobians of independently trained learners.
