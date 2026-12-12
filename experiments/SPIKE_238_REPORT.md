# Spike 238: Label smoothing caps β (dose-response test of the margin-flow mechanism)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 234 (P364): squared loss freezes β at interpolation, while logistic β keeps rising. **Theory:** `research/MARGIN_FLOW_THEORY.md`.

Label smoothing ε replaces the targets {0, 1} with {ε/2, 1 − ε/2}. The loss is then minimised at a finite margin, log((1 − ε/2)/(ε/2)), so the directional flow stops once that margin is reached. The theory predicts that β plateaus, at a level that rises as ε → 0 towards the unsmoothed logistic curve.

## Design

- **As Spike 224's GD arm:** the same 200 tasks × 10 seeds, width 32, init seed 22_400, centred output and GD lr 0.3.
- **Loss:** logistic with smoothed targets, at ε ∈ {0.2, 0.05, 0.01}.
- **Checkpoints:** t = 4,000 and 16,000, so τ = 1,200 and 4,800.
- **Reference:** the unsmoothed logistic curve of Spikes 224–225 at the same τ.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H238.1 | Strong smoothing freezes β | ε = 0.2: β(16k) − β(4k) ≤ 0.05 | ≥ 0.15 |
| H238.2 | Dose-response | β(16k) is strictly increasing as ε decreases: ε 0.2 < ε 0.05 < ε 0.01 < unsmoothed | Any adjacent pair reversed by more than 0.05 |
| H238.3 | Capping lowers sharpness | ε = 0.2: β(16k) ≤ 0.85 · β_unsmoothed(τ 4,800) | ≥ β_unsmoothed |

Anything between the bounds is NEITHER.

**Guard:** if any arm fits fewer than 50% of runs at 4k, every verdict is NO VERDICT.
