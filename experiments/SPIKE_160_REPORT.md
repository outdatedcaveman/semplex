# Spike 160: The missing quarter: is the path-norm gap tanh saturation, Adam geometry or margin?

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 155 (P282: the minimum-ℓ₁-path-norm completion matches width-8 tanh AdamW nets 76.5% of the time) and Spike 159 (P286: the gap does not close with a finer dictionary or wider nets). **Gaps:** A3, E2.

## Why this test

The steepest-descent derivation behind P282 assumes three things the real nets violate:
- **homogeneous units:** the path norm is exact for ReLU, but tanh saturates;
- **plain gradient geometry:** Adam's per-coordinate scaling turns steepest descent toward the ℓ∞ geometry of *all* parameters, whose dual is an ℓ₁ norm *within* units as well;
- **the max-margin limit:** finite training stops at finite margin.

Each violation gives a matched variant. The one that closes the gap identifies the missing term.

## Design (n = 4, Spike 139's 200 tasks)

- **Variant S, saturation.**
  - LP over **ReLU** units: 4,000 directions × 4 scales; φ = max(0, r(ŵ·x + b̂)); cost r.
  - Compared with new **ReLU** AdamW nets (`spike36.train(4, …, "relu", 10 seeds, width 8)`, seed 16,000).
- **Variant A, Adam geometry.**
  - Tanh LP whose unit cost is r·‖(ŵ, b̂)‖₁ instead of r (the ℓ₁-within-unit path norm).
  - Compared with Spike 139's tanh AdamW nets.
- **Variant G, plain gradient.**
  - Spike 155's tanh ℓ₂-path LP (reused).
  - Compared with new tanh nets trained by plain full-batch GD: lr 0.5, 6,000 steps, weight decay 1e-4, the Spike 36 initialisation, 10 seeds, seed 16,010.
- **Variant M, margin.**
  - Spike 155's tanh LP with margin m ∈ {0.25, 4} instead of 1.
  - Compared with Spike 139's tanh AdamW nets.
- **Measure.** `mode_match`, as in Spike 155. The reference value is 0.765.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H160.1 | Saturation is the missing term: with ReLU units on both sides the path norm is (nearly) exact | S `mode_match` ≥ 0.85 | ≤ 0.765 |
| H160.2 | Adam geometry is the missing term | A `mode_match` ≥ 0.815 or G `mode_match` ≥ 0.815 | both ≤ 0.765 |
| H160.3 | Finite margin is the missing term | max over m ∈ {0.25, 4} of `mode_match` ≥ 0.815 | both ≤ 0.765 |

Anything else is *neither*.

**Pre-stated reading.**
- Whichever hypothesis is held names the term the objective lacks. The theorem target becomes the corresponding refined norm: the ReLU path norm, an Adam-geometry norm, or a margin-dependent objective.
- **All broken:** the missing quarter is none of these three, and the remaining candidate is the finite-time, partial-data dynamics itself, i.e. no static objective.

## Commands

```
python -m experiments.spike160 run
python -m experiments.spike160 analyse
```

## Results

(to be filled after the run)
