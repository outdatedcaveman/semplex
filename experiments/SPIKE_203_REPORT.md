# Spike 203: What causes the flow law's positive bias? (diagnosis)

**Date:** 2026-12-09 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 185, 192 and 198 (P316, P324, P328: the per-run flow predicts the Occam-sides fraction within 0.03 from n = 5 to 10, but every error is an over-prediction, larger for ReLU). **Gaps:** A3/A6 (the open residual).

## Why this test

A consistently signed error suggests the flow is slightly *more converged or more Occam* than real nets. Three candidate causes:
1. **Horizon:** the flow runs 300 normalised steps; nets may sit at an earlier effective point.
2. **Step size:** larger flow steps may overshoot toward the circuit.
3. **Readout lag:** the flow refits the readout exactly every 10 steps, while nets train it jointly. An exact readout may sharpen the pull.

## Design (exploratory, on Spike 185's existing nets)

- Spike 185's 8 fresh cells: n = 5, 6 × tanh, ReLU × widths 16, 32, with 100 tasks each. The nets' actual fractions are already measured.
- Flow variants (same seeds as Spike 185, one change each): `steps` 100 or 1,000 (base 300); `eta` 0.025 or 0.1 (base 0.05); readout refit every step (base 10).
- **Measures:** mean signed bias (pred − actual) over the 8 cells, and the task-level Pearson r.

## Hypothesis and kill criterion

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H203.1 | One of the three named causes accounts for the bias | some variant halves \|mean bias\| relative to base while keeping r ≥ 0.9 | no variant does |

**Reading.** A held variant is a *candidate* correction, fitted here, so it must be tested prospectively on fresh cells before it replaces the law. Broken means the bias is not in the flow's horizon, step or readout. It would then lie in what the flow omits: momentum, weight decay, or finite width noise.

## Commands

```
python -m experiments.spike203 run
python -m experiments.spike203 analyse
```
