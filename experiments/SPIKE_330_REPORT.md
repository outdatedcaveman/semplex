# Spike 330: does the cancellation mechanism generalise to ReLU networks and to more irrelevant inputs?

**Date:** 2026-12-28 · **Status:** answered (BROKEN, HELD) · **Follows:** Spike 328 (P509).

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

Run 2026-12-28 (`experiments/results/spike330.json`; raw `spike330_relu_u2.json`, `spike330_tanh_u4.json`). All runs converged.

| cell | cancellation index A / N | ratio | inert-weight ratio A / N (descriptive) |
|---|---|---|---|
| ReLU, u = 2 | 0.521 / 0.453 | **1.15** | **7.09** |
| tanh, u = 4 | 0.633 / 0.802 | **0.79** | 1.45 |

| ID | Verdict | Measured |
|---|---|---|
| H330.1 | **BROKEN** | ReLU ratio 1.15 (bar ≤ 0.90; broken ≥ 1.00) |
| H330.2 | **HELD** | tanh at u = 4: 0.79 |

**Reading.**
- In tanh networks, the cancellation mechanism holds with four irrelevant inputs (0.79, close to 0.75 at u = 2) and the parity-gap retention effect persists (1.45).
- In ReLU networks the learning effect is much *stronger*: parity-gap tasks keep 7.1× more inert weight. But it does not run through cancellation, since parity-gap runs cancel slightly *less*.
- So the claim "cancellation is the general mechanism" is refuted. The effect is general but its mechanism depends on the activation.
- A natural candidate for ReLU is gating. A ReLU unit that is off on the rows where its inert input would matter receives no gradient there, so its inert weight is masked rather than cancelled. That is the smooth analogue of the threshold model's masked flips (P498). It was not tested here and is the next spike.
