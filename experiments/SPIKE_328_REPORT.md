# Spike 328: is the retained inert weight hidden by cancellation across units? (leap L3 mechanism, after Codex P745)

**Date:** 2026-12-28 · **Status:** pre-registered (no counted run yet) · **Follows:** Spike 325 (P506, margin mechanism refuted); Codex's semplex lane P742/P745 (the exact cost of *hiding* a parity sign in a tanh readout), now readable through Egon.

## Question

Spike 325 refuted the margin explanation of the parity-gap learning effect. Codex's P745 points elsewhere: a tanh network can carry a component that is *hidden* from its output, at a computable cost. The smooth analogue of Proposition 16's gauge directions is **cancellation**. Inert weights of several live units can be large while their combined first-order effect on the output is small, because the units' contributions, weighted by output weight and local slope, cancel.

**Hypothesis.** On parity-gap tasks, gradient descent keeps inert weight that is hidden by cross-unit cancellation.

## Setup

- **Training.** Identical to Spike 325: same tasks, matching, seeds (32502), u = 2.
- **Measure.** Per converged run, the cancellation index C = mean over rows ‖Σ_i v_i tanh′(z_i) w_i^inert‖ / mean over rows Σ_i |v_i| tanh′(z_i) ‖w_i^inert‖, summed over live units. C = 1 means no cancellation; C → 0 means full cancellation. Also the run's median inert-to-relevant ratio.
- **Script.** `python -m experiments.spike328 run` / `analyse` → `experiments/results/spike328.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H328.1 | Parity-gap runs cancel more | median C (parity gap) / median C (matched) ≤ 0.90 | ≥ 1.00 |
| H328.2 | Runs that cancel more keep more inert weight | Spearman(median inert ratio, −C) ≥ 0.2 over runs | ≤ 0 |

Otherwise NEITHER.

## Results

(none yet)
