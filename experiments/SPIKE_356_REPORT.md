# Spike 356: is the feature-learning razor made by weight decay?

**Date:** 2026-12-30 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 353 (P537: on top of the tempered prior, training adds about 2.9 nats per essential variable; post hoc) and Spike 354 (widths).

## Question and mechanism

Spike 139's recipe uses decoupled weight decay: each step multiplies every weight by (1 − lr·wd), with lr = 0.03 and wd = 0.03. Over 3000 steps, a first-layer weight that receives no gradient support shrinks to e^{−2.7} ≈ 7 % of its initial value.

The seen inputs never ask for dependence on an inert variable. So a completion that depends on one must keep weight on that input against the decay. That costs more than its prior volume alone would suggest.

The mechanism predicts:
- the extra essential-variable razor (TV's θ_nv) grows with wd;
- it is small without weight decay;
- at wd = 0.03 it reproduces Spike 353's value.

## Design

- **Training.** A verbatim copy of `spike36.train` (Spike 139's recipe: tanh, width 8, uncentred output, Adam lr 0.03, output scale 0.5, 3000 steps), with the weight-decay constant as a parameter, wd ∈ {0, 0.01, 0.03, 0.1}.
  - Spike 139's 200 tasks, 10 seeds per task.
  - New seeds, so wd = 0.03 is an independent replication of Spike 139.
- **Prior.** Spike 352's width-8 initialisation prior, the same initialisation distribution.
- **Fit.** TV law (T·log P_prior, −C, −K, −nv) on all tasks, via `spike354`'s functions, imported unchanged.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H356.1 | The extra razor grows with weight decay | θ_nv(TV) strictly increasing over wd = 0, 0.01, 0.03, 0.1 | θ_nv(0.1) ≤ θ_nv(0) |
| H356.2 | Without weight decay it is small | θ_nv(wd = 0) ≤ ½·θ_nv(wd = 0.03) | ≥ 0.9·θ_nv(wd = 0.03) |
| H356.3 | wd = 0.03 replicates Spike 353 | \|θ_nv(0.03) − 2.94\| ≤ 0.6 | otherwise |

Outcomes between the bounds are NEITHER.

## Results

(to be filled after the run)
