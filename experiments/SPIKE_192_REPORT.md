# Spike 192: The flow law prospectively at n = 8

**Date:** 2026-12-07 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 185 (P316: the per-run flow predicted 8 fresh cells at n = 5, 6 within 0.03; A3 closed). **Gaps:** A3's open extension (the n = 8 case), E1 and E3.

## Why this test

P316 is verified only at n ≤ 6. At n = 8 the hypothesis space is 2²⁵⁶. The minimum circuits come from the compiler's *sampled* solutions (Spike 50's graded shares p), not an enumeration, and the seen fraction is 25–38%. If the law holds here, unchanged, the mechanism scales.

## Design

- **Tasks.**
  - Spike 50's two n = 8 cells: n8_s64 (64 of 256 inputs seen) and n8_s96 (96 seen), with 100 tasks each.
  - Only tasks the compiler solved with ≥ 1 sampled circuit are kept.
  - The Occam completion at a held-out input is the majority of sampled minimum circuits (p > 0.5); at ties it falls back to the kernel.
- **Kernel.** Spike 36's analytic tanh/ReLU NTK at n = 8.
- **Cells.** 2 cells × {tanh, ReLU} × width m ∈ {16, 32}, giving 8 cells.
- **Predictions.** The per-run Adam-scaled flow (unchanged from Spikes 177 and 185; 5 runs per task) is written by `predict` and committed before `nets` runs.
- **Nets.** The AdamW recipe of Spikes 177 and 185 at width m, 10 fresh seeds per task, 3,000 steps. Only fitted nets are scored.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H192.1 | The flow law predicts the Occam-sides fraction at n = 8 | \|pred − actual\| ≤ 0.03 in ≥ 6 of 8 cells | ≥ 0.10 in ≥ 2 |
| H192.2 | …task by task | pooled Pearson r ≥ 0.6 | ≤ 0.2 |

Anything else is *neither*. Cells where under half the nets fit are reported, not excluded.

## Commands

```
python -m experiments.spike192 predict   # commit predictions.json before nets
python -m experiments.spike192 nets
python -m experiments.spike192 analyse
```
