# Spike 114: Deeper transformers, with and without NextLat

**Date:** 2026-12-03 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 111 (P236: at depth 2, NextLat moved the state toward the GRU's without raising fit; 3 of 16 automata learned). **Gap:** A12.

## Design

- **Models.** 4-layer causal transformers (width 64, 4 heads, pre-norm), standard and NextLat (λ = 1, as Spike 111). Same recipe and seed as Spike 111's transformer, on the 16 Spike 87 automata.
- **Transfer.** Spike 111's swap test into Spike 113's saved `gru_a` recipients.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H114.1 | Depth is the bottleneck | standard depth-4 learns ≥ 8 of 16 to fit ≥ 0.99 | ≤ 3 (no better than depth 2) |
| H114.2 | At depth 4, NextLat lifts learning | NextLat − standard ≥ +2 automata | ≤ 0 |
| H114.3 | At depth 4, NextLat brings the state closer to the GRU's | pooled transfer NextLat − standard ≥ +0.05 | ≤ 0 |

Anything else is *neither*.

## Results

`experiments/results/spike114.json`: 16 automata.

| | fit ≥ 0.99 | mean fit | transfer into the GRU |
|---|---|---|---|
| depth 2 standard (Spike 111) | 3 | 0.930 | 0.781 |
| depth 2 NextLat (Spike 111) | 3 | 0.935 | 0.854 |
| depth 4 standard | 5 | 0.959 | 0.800 |
| depth 4 NextLat | 5 | 0.969 | **0.923** |

NextLat transfers better on **15 of 16** automata at depth 4. ρ(fit, transfer): standard 0.79, NextLat 0.69.

### Verdicts

- **H114.1 NEITHER:** 5 of 16 learned, against 3 at depth 2.
- **H114.2 BROKEN:** NextLat adds no learned automata (5 → 5).
- **H114.3 HELD:** +0.124 transfer.

### Reading

- Depth helps a little (3 → 5 automata learned; mean fit 0.93 → 0.96) but is not the whole bottleneck.
- NextLat again leaves fit unchanged while pulling the state toward the GRU's. The effect is larger at depth 4 (+0.12, transfer 0.92) than at depth 2 (+0.07).
- Twice now, a belief-state objective makes the transformer's internal state much closer to the shared recurrent state without making its outputs more correct: *state convergence and task accuracy dissociate*. The shared state is reachable by transformers. What they lack for these automata is not the state but its reliable use.
