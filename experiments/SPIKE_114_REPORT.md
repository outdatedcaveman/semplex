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

*(Pre-registered: nothing has been run.)*
