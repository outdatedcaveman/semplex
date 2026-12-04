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

*(Pre-registered: nothing has been run.)*
