# Spike 111: NextLat transformers. Does a belief-state objective make transformers learn the automata and share the GRU's state?

**Date:** 2026-12-03 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 109 (transformers learned 3 of 16 automata; exploratory: their transfer rose with fit, ρ 0.80). **Gap:** A12. **Source:** Teoh et al., *Next-Latent Prediction Transformers Learn Compact World Models*, arXiv:2511.05963 (Thm 3.2: next-token plus transition consistency imply a belief state).

## Design

- **Automata and recipients.** Spike 87's 16 automata. The GRU recipient is retrained exactly as Spike 109's `gru_a` (same seed).
- **Transformers.**
  - `tf`: Spike 109's transformer, same seed and recipe (retrained).
  - `nextlat`: the same transformer, same seed. Its loss adds λ = 1 times a next-latent term. A 2-layer MLP predicts h_{t+1} (stop-gradient) from [h_t, embedding(x_{t+1})], and the readout is also applied to the predicted latent.
- **Transfer.** Spike 109's swap test (Procrustes map into the GRU recipient, accuracy at informative suffix positions) over all 16 automata, pooled by informative positions; plus a random-rotation control.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H111.1 | NextLat lifts learning | #automata with fit ≥ 0.99: NextLat − standard ≥ 4 | ≤ 0 |
| H111.2 | NextLat makes the transformer's state transportable | pooled transfer: NextLat − standard ≥ +0.05 | ≤ 0 |
| H111.3 | Transfer tracks how well the automaton is learned (replicates Spike 109's exploratory result) | ρ(fit, transfer) over the 16 NextLat runs ≥ 0.5 | ≤ 0.1 |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
