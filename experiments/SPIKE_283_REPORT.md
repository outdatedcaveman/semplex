# Spike 283: complexity reciprocity across models: formula size versus threshold-circuit cost at n = 3 (Occam Correspondence OC6)

**Date:** 2026-12-27 · **Status:** answered (pre-registered in 9647bf9; verdicts below) · **Data:** formula complexities L(f) from Spike 278 (`experiments/results/spike278.json`) and the exact n = 3 threshold atlas (`atlas/PERIODIC_TABLE_n3.md`; 14 NPN classes).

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

`python -m experiments.spike283 run` → `experiments/results/spike283.json`.
- Excluded, because L > 7: exactly-two-of-3 and XOR3.
- N = 12 classes.

| class | cost | L |
|---|---|---|
| constant | 1 | 0 |
| projection | 1 | 1 |
| AND2 | 1 | 2 |
| AND3, x0∧(x1∨x2) | 1 | 3 |
| MAJ3 | 1 | 5 |
| XOR2, MUX | 3 | 4 |
| x0∧(x1⊕x2), unnamed 0x1c | 3 | 5 |
| all-equal, (x0∧x1)⊕x2 | 3 | 6 |

| ID | Verdict | Measured | Bar |
|---|---|---|---|
| H283.1 | **NEITHER** | Best line matches 6 of 12 classes: the horizontal line cost = 1 | held ≥ 10; broken < 6 |
| H283.2 | **NEITHER** | Spearman ρ(L, cost) = 0.73 | held ≥ 0.9; broken < 0.5 |

**What it means.**
- Formula size and threshold cost are ordered alike but not affinely related.
- Within threshold cost 1, formula size ranges from 0 to 5: majority is a single neuron but needs 5 leaves.
- Within cost 3 it ranges from 4 to 6.
- The two models price different things. Threshold units buy weighted counting cheaply, which formulas cannot, so no single affine "height" links them at n = 3. OC6's strong form is not supported. A model-specific correction, e.g. a threshold-symmetric part, would be needed.
