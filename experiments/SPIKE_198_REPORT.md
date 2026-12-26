# Spike 198: The flow law prospectively at n = 10

**Date:** 2026-12-07 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 185 and 192 (P316, P324: prospective at n = 5, 6 and 8). **Gaps:** A3/A6 extension (E3).

## Design

Spike 192's design and code, unchanged except for:
- **Cell:** Spike 50's n10_s80 (80 of 1,024 inputs seen; 100 tasks; tasks with ≥ 1 sampled minimum circuit).
- **Kernel:** the analytic NTK with 100,000 Monte-Carlo samples (memory).
- **Cells:** {tanh, ReLU} × width {16, 32}, giving 4 cells.
- **Seeds:** flow seed 19,200 + [relu] + m, net seed 19,250 + [relu] + m, as in Spike 192's code for a non-s96 cell.

Predictions are committed before the nets are trained.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H198.1 | The flow law predicts the Occam-sides fraction at n = 10 | \|pred − actual\| ≤ 0.03 in ≥ 3 of 4 cells | ≥ 0.10 in ≥ 2 |
| H198.2 | …task by task | Pearson r ≥ 0.6 | ≤ 0.2 |

Anything else is *neither*.

## Commands

```
python -m experiments.spike198 predict   # commit predictions.json before nets
python -m experiments.spike198 nets
python -m experiments.spike198 analyse
```
