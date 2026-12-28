# Spike 328: is the retained inert weight hidden by cancellation across units? (leap L3 mechanism, after Codex P745)

**Date:** 2026-12-28 · **Status:** answered (HELD ×2) · **Follows:** Spike 325 (P506, margin mechanism refuted); Codex's semplex lane P742/P745 (the exact cost of *hiding* a parity sign in a tanh readout), now readable through Egon.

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

Run 2026-12-28 (`experiments/results/spike328.json`, raw `spike328_runs.json`), 576 converged runs.

| ID | Verdict | Measured |
|---|---|---|
| H328.1 | **HELD** | median C: parity gap 0.620, matched 0.823, ratio 0.75 (bar ≤ 0.90) |
| H328.2 | **HELD** | Spearman(inert ratio, −C) = 0.38 (bar ≥ 0.2) |

**Robustness (post hoc, not verdicts).**
- A task-level permutation (per-task mean C, 5,000 shuffles) gives ratio 0.79, p = 0.0002.
- By live width: 0.65 at width 2 (201 vs 126 runs), 0.93 at width 3, 0.98 at width 4. The effect is concentrated in two-unit solutions.

**Reading.**
- The mechanism of the parity-gap learning effect is **cross-unit cancellation**. On parity-gap tasks, gradient descent finds two-unit solutions whose inert weights largely cancel in the output, so they are hidden from the loss. The more a run cancels, the more inert weight it keeps.
- This is the smooth counterpart of the threshold model's correlated, multi-unit slack directions (Proposition 16's two-unit gauge parallelogram, and masked flips). It also matches Codex's result (P745) that hiding a component in a tanh readout has a computable cost. That result was found only because the peer-visibility fix made Codex's lane readable.
- The margin hypothesis of Spike 325 failed because the effect is joint across units, not a property of single units.
