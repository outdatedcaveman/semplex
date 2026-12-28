# Spike 330: does the cancellation mechanism generalise to ReLU networks and to more irrelevant inputs?

**Date:** 2026-12-28 · **Status:** pre-registered (no counted run yet) · **Follows:** Spike 328 (P509).

## Question

Spike 328 found that width-8 tanh networks keep inert weight on parity-gap tasks hidden by cross-unit cancellation (cancellation index 0.62 against 0.82, u = 2). If this is the smooth counterpart of the threshold model's multi-unit slack directions, it should not depend on the tanh nonlinearity, nor on there being only two irrelevant inputs. This spike switches to a different front from the counting work (rule 6): learning dynamics in a second architecture.

## Setup

- **Unchanged from Spike 328:** tasks, matching, width 8, learning rate, steps, initialisation scale, liveness and the cancellation index (with the activation's own derivative).
- **Cells:**
  - **ReLU, u = 2:** activation max(z, 0); seed base 33102.
  - **tanh, u = 4:** 256 rows per task; seed base 33004.
- **Script.** `python -m experiments.spike330 run relu 2`, `python -m experiments.spike330 run tanh 4`, then `analyse` → `experiments/results/spike330.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H330.1 | Cancellation in ReLU networks | median per-task cancellation index, parity gap / matched ≤ 0.90 (ReLU, u = 2) | ≥ 1.00 |
| H330.2 | Cancellation with four irrelevant inputs | same ratio ≤ 0.90 (tanh, u = 4) | ≥ 1.00 |

Otherwise NEITHER. The inert-weight ratio (parity gap / matched) is reported descriptively for both cells.

## Results

(none yet)
