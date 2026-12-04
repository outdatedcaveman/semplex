# Spike 134: Prospective test of the reduced mechanism at n = 8

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 132–133 (P255, P256: at n = 6 the reduced local residual-correlation model predicts trained nets as well as other trained nets do). **Gaps:** A3, E3 (scale).

## Design

- **Tasks.** Spike 50's `n8_s64` cell: 100 targets at n = 8, 64 of 256 inputs seen.
- **Reused from Spike 50:** the saved trained nets (tanh width 8, 10 seeds), the graded circuit consensus p̂ (20 sampled minimum circuits) and the NTK.
- **Model.** The reduced model of Spike 132, unchanged except n = 8: 8 units, 300 steps, η = 0.05, readout refit every 10 steps; 5 seeds; seed 13,400.
- **Ceiling.** As Spike 133: each of five fitted nets against the majority of 5 other fitted nets (tasks with ≥ 6 fitted nets).

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H134.1 | At n = 8 the reduced mechanism still matches the seed ceiling | model / ceiling ≥ 0.98 | ≤ 0.93 |
| H134.2 | It predicts nets at least as well as the graded circuit consensus | model − graded ≥ 0 | ≤ −0.03 |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
