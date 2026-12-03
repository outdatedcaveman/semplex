# Spike 115: Plato's Key and its circuit bias at n = 8 and on real data

**Date:** 2026-12-03 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 108 and 112 (P232, P235: rotated keys transfer the donor's answer, and circuit answers transfer more easily, beyond margin, at n = 6). **Gaps:** A11, E3, A2.

## Design

- **Settings.**
  - **n8:** Spike 50's `n8_s64` tasks (100 targets, 64 of 256 inputs seen). The circuit answer is p̂ > 0.5 from its 20 sampled minimum circuits (ties go to the kernel).
  - **real:** Spike 101's tasks on six datasets (240 splits; seen cells are the care set, held-out cells are scored). The circuit answer is the majority of Spike 101's 20 minimum circuits.
- **Nets.** tanh width 8 and ReLU width 32 (the Spike 108 recipe), 2 seeds each, seeds 11,500 and 11,501.
- **Pairs.** tanh8 → tanh8 and tanh8 → relu32.
- **Maps.** Spike 108's centred Procrustes plus scale, fitted on seen inputs; random and shuffled controls.
- **Points.** All held-out disagreement points, pooled per setting. The circuit asymmetry is margin-stratified as in Spike 112.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H115.1 | Rotated keys transfer in both settings | min over settings of [rot − max(control)] ≥ 0.10 | ≤ 0.03 |
| H115.2 | The circuit bias holds at n = 8 | stratified asymmetry ≥ 0.05 | ≤ 0 |
| H115.3 | The circuit bias holds on real data | stratified asymmetry ≥ 0.05 | ≤ 0 |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
