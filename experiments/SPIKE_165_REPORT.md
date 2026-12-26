# Spike 165: The Adam-scaled flow on the earlier settings: one simulator for all regimes?

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 161 (P288: Adam per-coordinate scaling of the local residual-correlation update restores the seed ceiling on sparse XOR, 1.006). **Gaps:** A3, E1.

## Why this test

The base flow reaches the ceiling on the Boolean settings (P256, P261) but not on noisy sparse XOR. The Adam-scaled flow fixes the latter. If it is also at the ceiling on the Boolean settings, one simulator covers every regime tested. If it does worse there, the two variants describe different regimes.

## Design

- **Settings (nets reused, frozen):**
  - (i) n = 6, width 8: Spike 36's tanh nets, 300 tasks × 10 seeds;
  - (ii) n = 6, width 32: Spike 137's nets.
- **Flow.** Spike 161's `adam` variant, unchanged:
  - Adam (lr 0.03) on the local residual-correlation direction;
  - 3,000 steps, exact readout every 100 steps;
  - width matching the nets, 5 seeds, seed 16,500 + task.
  - Inputs: seen cells as the training set, held-out cells as the test set.
- **Measure.** Mean over tasks of `agree / ceiling`, with the ceiling as in Spike 133.
- **References.** Base flow: 1.000 (width 8, P256) and 0.997 (width 32, P261).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H165.1 | The Adam-scaled flow is at the ceiling at width 8 | ≥ 0.99 | ≤ 0.95 |
| H165.2 | …and at width 32 | ≥ 0.99 | ≤ 0.95 |
| H165.3 | It loses nothing against the base flow | both widths within 0.01 of the base flow or above | either 0.03 or more below |

Anything else is *neither*.

## Commands

```
python -m experiments.spike165 run
python -m experiments.spike165 analyse
```

## Results

`experiments/results/spike165.json`; raw outputs in `spike165_raw/`. 300 tasks per width; all flow seeds fit.

| setting | Adam-scaled flow / ceiling | base flow (reference) |
|---|---|---|
| n = 6, width 8 | **1.002** | 1.000 (P256) |
| n = 6, width 32 | **0.997** | 0.997 (P261) |

### Verdicts

- **H165.1 HELD** (1.002 ≥ 0.99).
- **H165.2 HELD** (0.997 ≥ 0.99).
- **H165.3 HELD.** It is no worse than the base flow at either width (+0.002, +0.000).

### What this means

- **One simulator covers every regime tested.** The Adam-scaled flow is the local residual-correlation update with Adam's per-coordinate scaling and an exact readout. It sits at the seed ceiling on the Boolean settings (here), and on noisy sparse XOR where the base flow had dropped (P288: 1.006).
- The mechanism's statement can be made uniform: *each hidden unit follows the σ′-weighted correlation of its input with the label residual, scaled as the optimiser scales it.*
