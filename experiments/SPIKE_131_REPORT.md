# Spike 131: Does joint refinement (back-fitting) close the gap to the circuit majority?

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 130 (P252: greedy residual boosting over threshold units recovers 60% of the kernel-to-circuit gap; its units fit the seen labels on only 36% of tasks). **Gap:** A3.

## Design

Spike 130's tasks, bank, nets and readouts are reused. Back-fitting:
1. Start from the greedy pair.
2. For 5 rounds, re-select unit 1 as the threshold unit most correlated with the residual of the one-unit model on unit 2, then re-select unit 2 against the residual of unit 1.
3. Fit a readout on (u1, u2, u1·u2).

This is a coordinate-wise model of all units continuing to chase the residual left by the others: the slow joint refinement after discovery (P246).

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H131.1 | Back-fitting predicts nets as well as the circuit majority | agree(back-fit) ≥ agree(circuit majority) − 0.01 | ≤ agree(greedy) |
| H131.2 | Back-fitting finds jointly consistent units | back-fitted pairs fit all seen labels on ≥ 70% of tasks | ≤ 36% (no better than greedy) |

Anything else is *neither*.

## Results

`experiments/results/spike131.json`: 300 tasks.

**Agreement with trained nets (held-out):**
- back-fit 0.864;
- greedy 0.861;
- circuit majority 0.903;
- kernel 0.799.

Back-fitted pairs fit the seen labels on 37% of tasks. Share of the kernel-to-circuit gap: 63%.

### Verdicts

- **H131.1 NEITHER:** +0.003 over greedy.
- **H131.2 NEITHER:** 37%.

### Reading

- **Coordinate-wise refinement over the global threshold-unit bank does not close the gap.** Re-selecting each unit against the others' residual barely changes the prediction (+0.003) or the fit rate.
- So the missing ~40% is not "more of the same greedy choice". It lies in what the global max-correlation criterion leaves out:
  - **locality:** each unit's update is the σ′-weighted, *local* correlation around its own position (P248), so units choose hyperplanes near where they start, not the globally best ones;
  - **cooperation:** 8 units share the residual simultaneously.
- **Next model:** a *local* boosting predictor. Start units at random positions, move each by its σ′-weighted residual correlation, and score the result against nets. This sits between the greedy model (global, sequential) and the net (local, parallel).
