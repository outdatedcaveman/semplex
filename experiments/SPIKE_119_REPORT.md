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

`experiments/results/spike119.json`: 16 automata.

**Error rate by position** (every 5th position, averaged over automata):
- len-60 NextLat: [0.0, 0.0017, 0.0131, 0.0495, 0.0728, 0.0903, 0.0828, 0.0927, 0.0923, 0.0953, 0.093, 0.0983]
- len-60 standard: [0.0, 0.0027, 0.0161, 0.0538, 0.0867, 0.0964, 0.0886, 0.0934, 0.097, 0.1041, 0.0956, 0.1005]
- len-30 NextLat (Spike 117): [0.0, 0.0017, 0.0053, 0.0228, 0.0495, 0.0723]

**Key windows.**
- At t = 25–30: len-30 0.073, len-60 0.087 (ratio 1.18).
- At t = 50–60: NextLat 0.099, standard 0.099.

**Verdicts.**
- H119.1 HELD: ratio 1.18. Training on longer sequences does not lower the error at a given position.
- H119.2 NEITHER: growth from t = 25–30 to t = 50–60 is only ×1.14.
- H119.3 NEITHER: NextLat reduces late error by 0.2%.

**Reading.**
- The transformer's state loss is a **composition-depth** limit, not a training-length artefact. At the same position, error is as high or higher after training on twice-longer sequences.
- The error does **not** grow without bound. It rises over the first ~25 letters and then **saturates** at about 9–10%. That is the signature of automata whose reset letters resynchronise the state: the transformer tracks short compositions, loses longer ones, and recovers at each reset.
- NextLat does not change the error curve. Its benefit (P236, P239) is in the *geometry* of the state where it is tracked, not in tracking depth.
