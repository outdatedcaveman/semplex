# Spike 128: Does one recurrent layer remove the transformer's depth limit while keeping the shared state?

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 114, 117 and 119 (P239, P241, P245: depth-4 transformers learn 5 of 16 automata; they lose the state with composition depth, error saturating near 10%) and Spike 109 (P233: the shared GRU belief state). **Gap:** A12.

## Design

- **Arms.** The depth-4 transformer of Spike 114 (`tf4`), and the same transformer with one GRU layer (64 units) between its output and the readout (`hybrid`). Same seed and recipe (6,000 Adam steps, length 30), Spike 87's 16 automata.
- **Measures.**
  - fit;
  - error by position;
  - Spike 111's transfer test of the final hidden state into Spike 113's saved GRU recipient.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H128.1 | Recurrence removes the learning failure | hybrid fits ≥ 0.99 on ≥ 14 of 16 automata | no more than tf4 |
| H128.2 | Recurrence removes the depth limit | hybrid mean error at positions 25–30 ≤ 0.01 | ≥ tf4's |
| H128.3 | The hybrid reaches the shared GRU state | pooled transfer into the GRU recipient ≥ 0.95 | ≤ tf4's |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
