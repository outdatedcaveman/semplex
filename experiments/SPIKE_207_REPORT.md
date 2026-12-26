# Spike 207: Does momentum or weight decay in the flow remove its ReLU bias?

**Date:** 2026-12-09 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 203 and 206 (P335, P336: the flow law's residual over-prediction is ReLU-specific, +0.021, and is not horizon, step size, readout or dead units). **Gaps:** A3 (residual).

## Design (diagnosis on Spike 185's existing nets)

- Spike 185's 8 fresh cells, same flow seeds.
- **Variants** of the per-unit normalised flow:
  - *momentum:* the normalised direction is averaged with β = 0.9, as Adam's first moment does;
  - *decay:* each step shrinks the step scale by 0.03 × 0.05, mirroring the nets' AdamW weight decay at the flow's step size;
  - *both*.
- **Score.** Per-cell bias (pred − actual) split by activation, and the task-level Pearson r.

## Hypothesis and kill criterion

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H207.1 | Momentum or weight decay accounts for the ReLU bias | some variant halves \|mean ReLU bias\| relative to base, keeps \|tanh bias\| ≤ 0.01 and r ≥ 0.9 | no variant does |

**Reading.** A held variant is a candidate correction and must be confirmed prospectively on fresh cells. If broken, all the optimiser-level causes tested are excluded, and the residual lies in finite-width noise or the readout's training dynamics.

## Commands

```
python -m experiments.spike207 run
python -m experiments.spike207 analyse
```
