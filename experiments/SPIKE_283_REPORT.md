# Spike 283: complexity reciprocity across models: formula size versus threshold-circuit cost at n = 3 (Occam Correspondence OC6)

**Date:** 2026-12-27 · **Status:** pre-registered (this commit, before any comparison) · **Data:** formula complexities L(f) from Spike 278 (`experiments/results/spike278.json`) and the exact n = 3 threshold atlas (`atlas/PERIODIC_TABLE_n3.md`; 14 NPN classes).

## Question

OC6 says the complexities of one task in different models are "local components" of one height, related by a fixed affine law. This spike tests the cheapest instance: threshold-circuit cost (neurons) as an affine function of the formula codimension L + 1, across the n = 3 NPN classes.

## Quantities

- For each NPN class:
  - L(f), the minimal And/Or formula leaves, from Spike 278;
  - the atlas cost in neurons.
- Classes whose L exceeds 7 (Spike 278's range) are excluded and listed. Expected: XOR3 and possibly exactly-two-of-3. N is the number of classes with known L.
- Best affine fit: over all lines through two class points (L + 1, cost), the line matching the most classes exactly.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H283.1 | Affine reciprocity: cost = a·(L + 1) + b exactly | The best line matches ≥ N − 2 classes | It matches < N/2 classes |
| H283.2 | Monotone reciprocity | Spearman ρ(L, cost) ≥ 0.9 | ρ < 0.5 |

Between the bounds is NEITHER.

**What a verdict means.** Both holding: one height seen in two models, a reciprocity law. H283.1 breaking: formula size and threshold cost are not affinely related, and OC6's strong form fails. H283.2 still asks whether they are at least ordered alike.

## Results

(to be filled after the comparison)
