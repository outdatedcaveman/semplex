# Spike 220: Does recalling the partner's representation make an association inherit its geometry?

**Date:** 2026-12-11 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 219 (P349: with label outputs, no inheritance; the two directions are separate lookups). **Gap:** A11.

## Why this test

A recall objective (cue → the partner's input representation) makes a shared code cheap, because one hidden code per concept can serve both directions. If inheritance appears here and not with labels, the macaque finding (Loggia et al. 2026) points to recall-like, predictive learning rather than to association per se. This matches P298 (latent prediction purifies semantic geometry).

## Design

- **Unchanged from Spike 219:** stimuli, random bijections, network 10 → 32 → 32 (tanh), Adam lr 10⁻², 2,000 full-batch steps, 20 seeds per arm, seed 21_900 + s, and the arms (A circle; B one-hot colours, control; C circle + weight decay 10⁻³).
- **Changed:** the output is linear with the input's dimension and is trained by MSE to reproduce the *partner's input vector*:
  - a shape cue's target is its partner colour's input encoding;
  - a colour cue's target is its partner shape's one-hot.
- **Fit.** A seed fits when nearest-neighbour decoding of every output among the 16 possible partner targets is correct.
- **Measure.** Inheritance, as in Spike 219, at **hidden layer 1**, which is not adjacent to the linear readout. Layer 2 is reported but carries no verdict, because a linear readout of circular targets makes layer 2 partly circular by construction.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H220.1 | Recall makes the shape code inherit the circle (layer 1) | mean(A) ≥ 0.50 | ≤ 0.20 |
| H220.2 | Inheritance needs the geometry | mean(A) − mean(B) ≥ 0.30 | ≤ 0.10 |
| H220.3 | Recall versus labels: the objective is the cause | mean(A, layer 1) − Spike 219's mean(A) ≥ 0.30 | ≤ 0.10 |

Anything between the two bounds is NEITHER. An arm with fewer than 10 fitted seeds gives NO VERDICT.
