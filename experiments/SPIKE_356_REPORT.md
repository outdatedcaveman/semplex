# Spike 356: is the feature-learning razor made by weight decay?

**Date:** 2026-12-30 · **Status:** answered (HELD ×1, NEITHER ×2) · **Follows:** Spike 353 (P537: on top of the tempered prior, training adds about 2.9 nats per essential variable; post hoc) and Spike 354 (widths).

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

Run on 2026-12-30, from the commit pre-registering this report (414d099). Results file: `experiments/results/spike356.json`; raw nets in `experiments/results/spike356_raw/`.

| wd | T | β (extra) | κ (extra) | θ_nv (extra) | held-out gain TV − T | fit rate |
|---|---|---|---|---|---|---|
| 0.0 | 1.48 | 0.74 | -0.12 | **2.29** | 0.052 | 0.999 |
| 0.01 | 1.42 | 0.89 | -0.12 | **2.40** | 0.074 | 1.000 |
| 0.03 | 1.35 | 0.98 | -0.15 | **2.87** | 0.090 | 1.000 |
| 0.1 | 1.37 | 0.88 | -0.14 | **2.59** | 0.082 | 1.000 |

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H356.1 | **NEITHER** | 2.29, 2.40, 2.87, 2.59: rises up to 0.03, then falls at 0.1; θ(0.1) > θ(0) | held: strictly increasing; broken: θ(0.1) ≤ θ(0) |
| H356.2 | **NEITHER** | θ(0)/θ(0.03) = 0.80 | held ≤ 0.5; broken ≥ 0.9 |
| H356.3 | **HELD** | θ(0.03) = 2.87 | within 0.6 of 2.94 |

## What this means

- **Weight decay is not the source of the feature-learning razor.**
  - Without any weight decay the extra razor is already 2.29 nats per essential variable, 80 % of its value at wd = 0.03.
  - Weight decay adds at most about 0.6, and too much of it (0.1) gives back part of that.
  - The decay mechanism proposed in this spike's motivation is therefore at most a minor contributor.
  - The razor is made by the loss-driven dynamics (Adam on CE) itself.
- **The decomposition replicates.**
  - On independent seeds at wd = 0.03: T = 1.35, β_extra = 0.99, θ_nv extra = 2.87 and κ extra = −0.15, against Spike 353's 1.34, 0.94, 2.94 and −0.10.
  - At every wd, the kernel's extra weight stays near 0 and the tempering T stays at 1.35–1.49.
- **Next.** The dynamics source needs a different candidate. The natural one is the implicit bias of CE gradient flow, which grows margins on the data directions and keeps weight off unsupported inputs. Two tests would locate it: (i) vary the optimiser (Adam against plain GD) and (ii) vary the training length.

