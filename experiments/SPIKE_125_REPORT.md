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

`experiments/results/spike125.json`: 1,000 nets per arm; pull over fitted nets.

| arm | fit rate | agree circuit | pull |
|---|---|---|---|
| full_adam | 1.000 | 0.895 | +0.0990 |
| residual100_then_readout | 0.984 | 0.880 | +0.0715 |
| fixed100_then_readout | 0.173 | 0.871 | +0.1066 |
| frozen_readout | 0.423 | 0.890 | +0.0675 |
| gd_0.3 | 1.000 | 0.901 | +0.0849 |
| gd_1.0 | 1.000 | 0.907 | +0.0922 |
| gd_3.0 | 1.000 | 0.906 | +0.0916 |

Selected GD lr = 0.3. Ratios:
- fixed / residual: 1.49;
- GD / Adam: 0.86;
- frozen readout / full: 0.68.

### Verdicts

- **H125.1 BROKEN:** 1.49. Caveat: only 17% of the fixed-weight nets fit.
- **H125.2 HELD:** 0.86; every GD learning rate gives 86–93% of the Adam pull.
- **H125.3 NEITHER:** 0.68; only 42% of nets fit with a frozen readout.

### Reading

- **Residual feedback is needed to *fit*, not to *bias* toward the circuit.** One hundred first-layer steps driven only by the fixed label correlation (½ − y), with no residual and no readout learning, produce features whose readout completes the circuit at least as strongly as full early training (pull 0.107 vs 0.071), on the nets they can fit.
  - The bias is in the **iterated local label-correlation (local Chow) flow itself**.
  - The residual makes the network fit the remaining labels.
  - The 17% fit rate means this is shown on a selected subset.
- **It is not an Adam artefact:** plain gradient descent gives the same pull (86–93%).
- **The pull lives in the first layer:** with the readout frozen at initialisation, first-layer learning alone yields 68% of the pull, but nets often fail to fit.
- **Mechanism, as it now stands (P247–P249):**
  - In the first ~100 steps, each hidden unit is repeatedly tilted toward the label–input correlation inside its own sensitive slab (the local Chow vector).
  - Iterating that flow moves units toward hyperplanes along which the labels separate locally. For two-unit threshold targets, those are the minimum circuit's hyperplanes.
  - The kernel this produces completes the circuit.
  - What remains is analytic: characterise the fixed points of the iterated local-Chow flow and prove they are the minimum circuit's hyperplanes for threshold-circuit targets.
