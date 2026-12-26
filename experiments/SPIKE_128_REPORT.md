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

`experiments/results/spike128.json`; raw outputs in `spike128_raw/` (one file per automaton). 16 automata.

| Arm | automata fit ≥ 0.99 | mean fit | mean error, positions 25–30 | transfer into the GRU recipient |
|---|---|---|---|---|
| tf4 | 5 / 16 | 0.959 | 0.088 | 0.794 |
| hybrid (tf4 + one GRU layer) | **16 / 16** | 1.000 | **0.000** | **0.998** |

### Verdicts

- **H128.1 HELD.** The hybrid fits every automaton (16 of 16, bar 14); tf4 fits 5.
- **H128.2 HELD.** The hybrid's error at positions 25–30 is 0.000 (bar ≤ 0.01), against 0.088 for tf4.
- **H128.3 HELD.** The hybrid's final state transfers into the saved GRU recipient at 0.998 (bar 0.95), against 0.794 for tf4.

### What this means

- One recurrent layer on top of a depth-4 transformer removes both the learning failure and the composition-depth limit of P245. It also brings the learned state into the same shared belief state the GRUs carry (P233), up to rotation.
- So the transformer's failure on these automata is architectural, a depth limit on composing the transition, and not a failure to find the state: attention already reaches it (P241).
- Read with P244, gated recurrence is what carries the shared state; the attention stack contributes features but not their maintenance.
- **Limits.** One recipe, length 30, 16 small automata. The hybrid's GRU layer could be doing all the work; an attention-free GRU control was not part of this spike (Spike 109's GRUs already fit these automata).
