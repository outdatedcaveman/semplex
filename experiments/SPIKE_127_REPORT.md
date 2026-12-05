# Spike 127: Are the fixed points of the iterated local-Chow flow the minimum circuit's hyperplanes?

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 123–125 (P247–P249: the pull is early first-layer adaptation along the iterated local label-correlation flow; residual feedback is not needed for the bias). **Gap:** A3.

## The prediction

Iterate, on each unit j, the update w_j ← w_j + η · c_j / ‖c_j‖ (norm kept), where

c_j = sign(W2_j) Σ_seen (y − ½) σ′(w_j·x + b_j) [x; 1].

There is no readout learning, no residual, and no loss. If this flow is the mechanism, its fixed points should be the minimum circuit's hyperplanes.

## Design

- **Tasks.** Spike 103's 100 cost-3 tasks with their sampled minimum circuits; 10 seeds; initialisation seed 12,700.
- **Flow.** 2,000 steps, η = 0.05.
- **Lock.** For a set of circuits, the max over circuits of the mean over the circuit's units of max_j |corr(net unit j, circuit unit)|, on all 64 inputs. Measured at initialisation and after the flow, against the task's own circuits and against the next task's (mismatch).
- **Readout.** After the flow, the readout only is trained (3,000 AdamW steps). Circuit agreement on held-out inputs is compared with full training from the same initialisation, on the same fitted nets.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H127.1 | The flow drives units onto the circuit's hyperplanes | median lock after the flow ≥ 0.85 | ≤ 0.60 |
| H127.2 | …specifically the task's own circuit | median (own − mismatched) lock ≥ 0.15 | ≤ 0 |
| H127.3 | Flow features complete the circuit as well as full training | on flow-fitted nets (≥ 100), agree(flow) − agree(full) ≥ −0.02 | ≤ −0.08 |

Anything else is *neither*.

## Results

`experiments/results/spike127.json`: 1,000 nets.

**Lock to the circuit** (median): initialisation 0.512; after the flow 0.586 (mismatched circuit 0.430, specificity 0.110). After the flow, only 0.1% of nets can fit with a trained readout.

**Verdicts.**
- H127.1 BROKEN.
- H127.2 NEITHER: specificity 0.11.
- H127.3 NO VERDICT: 1 fitted net.

**Reading.** **The pure local-Chow flow is not the mechanism on its own.** Run for 2,000 steps, it barely moves units toward the circuit (0.51 → 0.59, somewhat task-specific). It destroys the features' capacity to fit, consistent with units collapsing toward the same label-correlated direction.

Together with P249 (100 fixed-weight steps already gave circuit-biased features on the 17% of nets that fit), this revises the mechanism:
- the local-Chow direction *starts* units toward the circuit;
- **residual feedback** is what spreads them over *different* hyperplanes, by letting each unit chase the label correlation that is still unexplained;
- this is the staged discovery of P246.

The mechanism is therefore the *residual-driven* local-Chow flow, a boosting-like dynamic, not the fixed-weight flow. P249's "residual feedback is not needed for the bias" holds only for short runs on the nets that fit.
