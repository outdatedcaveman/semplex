# Spike 125: Ingredients of the early kernel adaptation

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 123 (P247: early first-layer adaptation carries the pull; freeze at step 100 keeps 71%);
- Spike 124 (P248: the update direction is the local Chow vector, but one giant step carries nothing).

**Gap:** A3.

## Design

All arms share one initialisation (seed 12,500), use Spike 103's 100 cost-3 tasks × 10 seeds, and are scored by pull = agreement with the circuit majority − agreement with the NTK on held-out inputs (fitted nets).

- `full_adam`: the Spike 36 recipe.
- `residual100_then_readout`: full training, with the first layer frozen after step 100.
- `fixed100_then_readout`: 100 first-layer Adam steps driven by the *fixed* label weighting (½ − y), i.e. p held at ½ with no residual feedback and the readout not trained. Then the first layer is frozen and the readout trained for 3,000 steps.
- `frozen_readout`: only the first layer trains; the readout stays at its initial values.
- `gd_lr`: plain gradient descent (weight decay 1e-3), 6,000 steps, lr ∈ {0.3, 1, 3}. Pre-registered selection: the highest fit rate, ties to the smaller lr.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H125.1 | Residual feedback is necessary | pull(fixed100) ≤ 0.5 × pull(residual100) | ≥ 0.9 × |
| H125.2 | The pull is not an Adam artefact | pull(selected GD) ≥ 0.7 × pull(full Adam) | ≤ 0.3 × |
| H125.3 | The pull is first-layer driven | pull(frozen readout) ≥ 0.7 × pull(full) | ≤ 0.3 × |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
