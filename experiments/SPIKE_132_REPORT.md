# Spike 132: A reduced model of the mechanism. Local residual-correlation flow with an exact readout

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- P247–P251: the pull is early first-layer adaptation by a residual-driven, local (σ′-weighted) label-correlation flow;
- P252–P253: a global greedy version recovers 60–63% of the kernel-to-circuit gap; the rest is locality and cooperation.

**Gap:** A3.

## The reduced model

Eight tanh units start at random positions (the N(0, 0.5) initialisation of the nets, an independent seed) and run for 300 steps. At each step:
- every unit moves by its *local residual correlation*, normalised to step size 0.05 of its norm (norm kept):
  c_j = sign(a_j) Σ_seen (y − p) σ′(w_j·x + b_j) [x; 1];
- the readout a is refit every 10 steps by exact logistic regression (batched Newton).

There is no co-training of the readout, no Adam, no weight decay and no loss on the first layer. The final readout is exact logistic regression. Five model seeds per task; the prediction is their majority.

## Design

- **Tasks.** The 300 Spike 36 tasks (n = 6), with their saved trained nets (10 seeds), circuit majorities, kernel, and Spike 130's greedy predictor.
- **Measure.** Agreement of each predictor with fitted nets on held-out inputs, on tasks where at least one model seed fits.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H132.1 | The reduced mechanism predicts nets as well as the circuit majority | agree(model) ≥ agree(circuit) − 0.01 | ≤ agree(kernel) |
| H132.2 | Locality and parallel cooperation add to greedy selection | agree(model) − agree(greedy) ≥ +0.02 | ≤ 0 |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
