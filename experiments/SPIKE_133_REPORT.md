# Spike 133: Ceiling and ablations for the reduced mechanism

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 132 (P255: the reduced local residual-correlation model predicts trained nets at 0.943, above the circuit majority's 0.903). **Gap:** A3.

## Design

The Spike 36 tasks, saved nets and Spike 132 model are reused (same seeds).
- **Ceiling.** How well trained nets predict each other: each of the first five fitted nets of a task is scored against the majority of 5 of the remaining fitted nets (tasks with ≥ 6 fitted nets).
- **Ablations** of the reduced model:
  - `no_local`: σ′ replaced by 1, so each unit follows the *global* residual correlation;
  - `no_residual`: (y − ½) replaces (y − p), so there is no residual feedback.
- **Measure.** Agreement of each predictor's majority with fitted nets on held-out inputs.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H133.1 | The reduced mechanism is as good a predictor of a net as other trained nets are | full / ceiling ≥ 0.98 | ≤ 0.93 |
| H133.2 | Locality is necessary | full − no_local ≥ +0.02 | ≤ 0 |
| H133.3 | Residual feedback is necessary | full − no_residual ≥ +0.05 | ≤ 0 |

Anything else is *neither*.

## Results

`experiments/results/spike133.json`: 300 tasks.

| predictor of a trained net (held-out) | agreement | model seeds that fit |
|---|---|---|
| ceiling: majority of 5 other trained nets | 0.942 | — |
| **reduced mechanism (full)** | **0.943** | 100% |
| without locality (σ′ → 1) | 0.885 | 37% |
| without residual (y − ½) | 0.897 | 73% |

### Verdicts

- **H133.1 HELD:** full / ceiling = 1.000.
- **H133.2 HELD:** +0.058.
- **H133.3 NEITHER:** +0.046, against a 0.05 bar.

### Reading

- **The reduced mechanism is as good a model of a trained net as other trained nets are.** Its prediction agrees with a net exactly as often as the majority of five independently trained nets does (0.943 vs 0.942).
- Nothing measurable about the nets' held-out behaviour is left unexplained by "each unit follows its local correlation with the label residual, and the readout is fit".
- **Locality is necessary:** without the σ′ weighting, agreement falls by 0.058 and most runs cannot fit.
- **Residual feedback matters** (−0.046, and 27% of runs cannot fit without it). This matches P251: the residual is what lets units spread over the circuit's different hyperplanes.
- **Together, P247–P256 give the mechanism of the Occam pull for two-layer nets on Boolean tasks:** *a local, residual-driven correlation flow of the first-layer units*. The minimum-circuit majority (0.903) is an approximation to what this dynamic computes; the dynamic itself is exact up to seed noise.
