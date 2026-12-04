# Spike 119: Is the transformer's growing state loss about composition depth or about training length?

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 117 (P241: depth-4 NextLat transformers lose the state with position, errors 0 → 11% by t = 30, at the edge of the training length). **Gap:** A12.

## Design

- **Models.** Depth-4 transformers, standard and NextLat (Spike 114's builder and loss), trained on **length-60** sequences (batch 32, 6,000 steps, same seeds as Spike 114). Spike 87's 16 automata.
- **Error by position.** Error rate at t = 1…60 on 400 fresh sequences, averaged over automata.
- **Reference.** Spike 117's error-by-position curves of the length-30 NextLat models (same seed and objective).

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H119.1 | Error growth is about composition depth, not unseen positions: training on longer sequences does not lower the error at t = 25–30 | len-60 / len-30 NextLat error at t = 25–30 ≥ 0.8 | ≤ 0.5 |
| H119.2 | Error keeps growing with depth | len-60 NextLat error at t = 50–60 ≥ 1.5 × at t = 25–30 | ≤ 1.0 |
| H119.3 | NextLat slows the loss | NextLat error at t = 50–60 is ≥ 20% lower than standard's | not lower |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
