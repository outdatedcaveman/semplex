# Spike 225: Does β keep growing as log t? A prospective test at 16k and 64k steps

**Date:** 2026-12-11 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 224 (P354: β rises through training; exploratory fits give β ≈ 1.206 + 0.1915·log₂t for GD and β ≈ 1.609 + 0.1647·log₂t for Adam over 25–4,000 steps). **Gaps:** U1, E2.

## Frozen predictions (from P354's fits, before this run)

| optimiser | 16,000 steps | 64,000 steps |
|---|---|---|
| GD | 3.88 | 4.26 |
| Adam | 3.91 | 4.24 |

## Design

- **Training.** Spike 224's trainer, its seeds (22_400 for GD, 22_401 for Adam), the same 200 tasks × 10 seeds, extended to 64,000 steps.
- **Checkpoints** at 4,000 (a replication), 8,000, 16,000, 32,000 and 64,000.
- **β** fitted as in Spike 224.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H225.1 | Logarithmic annealing continues: the frozen log-t fit predicts β at 16k and 64k | all four predictions within 10% | β(64k) ≤ β(4k) for either optimiser (growth has stopped) |
| H225.2 | Replication | β at 4,000 within 3% of P354's values (3.46 GD, 3.50 Adam) | > 10% off |

Anything between the two bounds is NEITHER. Values are rounded to 6 decimals before comparison.

## Run note (before any result)

The first run was lost when the container was restarted. `run` now accepts an optimiser argument, so GD and Adam train in parallel processes. The seeds, training, checkpoints and analysis are unchanged.
