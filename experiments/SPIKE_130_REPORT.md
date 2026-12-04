# Spike 130: A mechanistic predictor. Does greedy residual boosting over threshold units predict trained nets as well as the circuit majority?

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 122–127 (P246–P251). The pull is early first-layer adaptation by a *residual-driven* local label-correlation flow, discovering hyperplanes one at a time. **Gap:** A3 (and A4: one predictor for the net).

## The model

If each unit chases the label correlation that is still unexplained, the net behaves like **greedy boosting over threshold units**:
1. Pick the threshold unit most correlated with the seen labels.
2. Fit the readout on it and compute the residual y − p̂.
3. Pick the threshold unit most correlated with that residual.
4. Fit a readout on (u1, u2, u1·u2) and predict the held-out inputs.

This predictor uses no circuit search, no kernel and no training. If it matches trained nets as well as the circuit majority does, the mechanism *generates* the Occam pull.

## Design

- **Tasks.** The 300 Spike 36 tasks at n = 6 (cost 1 or 3), with their saved trained nets (`nets_n6_tanh.json`, 10 seeds) and circuit majorities.
- **Threshold-unit bank.** All step units with integer weights in [−2, 2]⁶ and bias in [−6, 6], deduplicated by truth table.
- **Readouts.** Logistic regression with C = 100.
- **Measure.** Agreement with fitted nets on held-out inputs, for the greedy predictor, the circuit majority and the NTK.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H130.1 | Greedy residual boosting predicts nets as well as the circuit majority | agree(greedy) ≥ agree(circuit majority) − 0.01 | agree(greedy) ≤ agree(kernel) |
| H130.2 | It beats the kernel | agree(greedy) − agree(kernel) ≥ +0.05 | ≤ 0 |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
