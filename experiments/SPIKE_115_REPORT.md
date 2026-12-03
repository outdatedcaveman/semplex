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

`experiments/results/spike115.json`.

| setting | disagreement points | rot | random | shuffled | circuit asymmetry (raw / margin-stratified) |
|---|---|---|---|---|---|
| n = 8 | 3438 | 0.748 | 0.501 | 0.507 | +0.129 / **+0.116** |
| real (6 datasets) | 763 | 0.784 | 0.467 | 0.501 | +0.069 / +0.048 |

**Verdicts.**
- H115.1 HELD: margins over the controls +0.24 at n = 8 and +0.28 on real data.
- H115.2 HELD: +0.116 at n = 8.
- H115.3 NEITHER: +0.048 on real data, just under the +0.05 bar (raw +0.069).

**Reading.**
- Plato's Key generalises: rotated keys transfer the donor's answer at n = 8 (0.75 against 0.50 controls) and on all six real datasets (0.78 against 0.47–0.50).
- The circuit bias of the shared geometry holds at n = 8 at the n = 6 size (+0.12 after margin control).
- On real data it is about half as large (+0.05), the same direction as at n = 6 but not reaching the bar. That is consistent with Spike 101, where the circuit majority predicts real-data nets in 4 of 6 datasets only.
