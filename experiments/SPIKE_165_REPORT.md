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

(to be filled after the run)
