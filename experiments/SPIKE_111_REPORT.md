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

`experiments/results/spike111.json`: 16 automata. The GRU recipients fit all 16 (1.00).

| | automata with fit ≥ 0.99 | mean fit | transfer into the GRU (rot) | random control |
|---|---|---|---|---|
| standard transformer | 3 | 0.930 | 0.781 | 0.665 |
| NextLat transformer | 3 | 0.935 | **0.854** | 0.662 |

NextLat transfers better on **16 of 16** automata. ρ(fit, transfer) over NextLat runs = 0.876.

### Verdicts

- **H111.1 BROKEN:** no gain in the number of automata learned (3 → 3); mean fit +0.006.
- **H111.2 HELD:** +0.073 pooled transfer.
- **H111.3 HELD:** ρ = 0.88, replicating Spike 109's exploratory 0.80 prospectively.

### Reading

- **NextLat does not make the transformer *answer* better, but it makes its *state* more like the GRU's belief state.** Transfer into a GRU rises on 16/16 automata (pooled 0.78 → 0.85), with output accuracy essentially unchanged.
  - So state structure and output fit dissociate. A belief-state objective moves the transformer toward the shared, transportable state that recurrent learners reach, as Theorem 3.2 of the source predicts.
  - The fit bottleneck lies elsewhere (2 layers, positional attention), not in the absence of a state.
- **How well a transformer learns an automaton predicts how close its state is to the GRU's (ρ 0.88).** That supports P233's picture: one shared belief state, approached by learners to the degree they learn.
