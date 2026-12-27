# Spike 313: the two-class absorption law and gauge capacity at u = 2 (leaps L3 + L6)

**Date:** 2026-12-27 · **Status:** pre-registered (no run yet) · **Follows:** Spike 311 (H311.1 BROKEN, H311.2 HELD), Spike 302 (P483).

## Question

Spike 311 found, after looking at the data, that the 160 inert-absorbing three-neuron tasks at m = 4 are exactly two classes:
- the 96 slice-with-gap tasks (N₀ = 384, N₁ = 480);
- the 64 three-neuron functions that are threshold functions with integer weights in [−2, 2] (N₀ = 7,488, N₁ = 9,456).

This spike tests that law on unseen data, u = 2. It also tests leap L6's *gauge capacity*: if the slack that absorbs an inert weight is a single missing pre-activation value, the inert inputs together can use it at most once. Their weights then cannot add up across inputs, and the count grows **linearly**: N_u = N₀ + u·(N₁ − N₀), so N₂ = 2N₁ − N₀ (capacity 1). Pairs of opposite-sign inert weights that cancel could add a few networks, so a small excess is allowed by the weaker criterion.

## Setup

- **Counter.** The frozen `experiments/c/spike292_w3.c` (exact count of [3,1] unit-weight threshold networks), m = 4, u = 2, written to `experiments/results/spike313_raw/m4_u2.txt`. The u = 0, 1 counts are the frozen Spike 302 raw files.
- **Classes.** As in `experiments/spike311.py` (slice-with-gap family; weight-2 threshold functions, weights in [−2, 2]⁴), intersected with the 39,552 three-neuron tasks.
- **Script.** `python -m experiments.spike313 run` / `analyse` → `experiments/results/spike313.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H313.1 | No new absorbers at u = 2 | every three-neuron task outside the 160 has N₂ = N₀ | ≥ 10 such tasks have N₂ ≠ N₀ |
| H313.2 | The two classes are internally uniform | all 96 slice-with-gap tasks share one N₂, and all 64 weight-2 tasks share one N₂ | ≥ 3 distinct N₂ values within a class |
| H313.3 | Gauge capacity 1 (linear growth) | for all 160 absorbers, N₂ = 2N₁ − N₀ exactly | some class has N₂ ≥ N₀·(N₁/N₀)² (multiplicative growth, i.e. capacity grows with u), or N₂ < 2N₁ − N₀ |

Between the bounds is NEITHER. For H313.3, an excess over the linear value that is below the multiplicative value is NEITHER and is reported with its size.

## Results

(none yet)
