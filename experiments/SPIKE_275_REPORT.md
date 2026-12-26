# Spike 275: do connected components of a minimal network's solution set match the task's minimal circuits? (Copy-Frobenius CF8)

**Date:** 2026-12-26 · **Status:** answered (pre-registered in 5276f4d; verdicts below) · **Programme:** `research/COPY_FROBENIUS_PROGRAMME.md`, conjecture CF8, first move 1.

## Question

CF8 (a comparison theorem) predicts that the topology of the continuous solution set of a minimal-width network mirrors the discrete count of minimal circuits. In particular:

**number of connected components (up to symmetry) = number of minimal circuits (up to symmetry).**

**Scope change from the programme note, recorded before the run.** First move 1 also proposed testing CF2 by counting integer-weight networks on a weight grid. That version is degenerate for threshold networks: every realisable f occupies an open cone of full dimension, so the grid count grows as q^D for every f and complexity can only enter the constant. CF2 is therefore tested in the variable-count direction, on formulas (Spike 274). This spike tests CF8 only.

## Setup

- **Tasks.** The 128 NPN classes of the n = 4 atlas (`atlas/table_n4.json`) with exact cost 3 neurons and minimal shape [2, 1]. f is the class representative's truth table.
- **Real solution set.** S_f is the set of real weights (w₁, t₁, w₂, t₂, v, t_out) of a [2, 1] threshold network that computes f. A hidden neuron is [w·x ≥ t]; the output is [v·h ≥ t_out].
  - S_f is a union of regions R(g₁, g₂, Ψ): products of the open convex cones of the threshold functions g₁, g₂ (on 4 inputs) and Ψ (on 2 inputs), taken over all triples with Ψ(g₁(x), g₂(x)) = f(x) for all x.
- **Wall-connectivity.** Two regions are adjacent if they differ in exactly one coordinate (g₁, g₂ or Ψ), and the two threshold functions in that coordinate differ at exactly one input point. Then their cones share a facet, the wall lies in S_f, and a generic path crosses it. Components are taken under this adjacency. Generic paths avoid codimension-2 faces, so pinch-point connections through lower-dimensional faces are not counted.
- **Symmetry group G (order 8).** Swap the two hidden neurons; negate either hidden neuron, with Ψ adjusted. These are symmetries of S_f up to measure-zero boundaries.
- **Components count.** comp(f) = the number of G-orbits of wall-components.
- **Minimal circuits count.** c(f) = the number of G-orbits of first-layer pairs {g₁, g₂} for which some threshold Ψ gives f = Ψ(g₁, g₂).
- **Enumeration.** Exhaustive over all ordered pairs of the 1,882 threshold functions on 4 inputs (count anchored to OEIS A000609) and all 14 threshold functions on 2 inputs.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H275.1 | Components = minimal circuits (CF8, exact) | comp(f) = c(f) for ≥ 90% of the 128 classes | comp(f) = c(f) for < 50% of classes |
| H275.2 | Components track minimal circuits (CF8, rank form) | Spearman ρ(comp, c) ≥ 0.8 over the 128 classes | ρ < 0.4 |

Anything between the bounds is NEITHER. Also reported: the distribution of c(f)/comp(f), i.e. how many minimal circuits merge per component.

**What a verdict means.**
- If H275.1 holds, minimal circuits are topologically isolated at minimal width, a first instance of CF8.
- If it breaks while H275.2 holds, the comparison survives only as a rank correlation, and minimal circuits merge along walls.
- If both break, CF8 fails at the first place one could check it.

## Results

`python -m experiments.spike275 run` → `experiments/results/spike275.json`. About 1 s per class.

| ID | Verdict | Measured | Bar |
|---|---|---|---|
| H275.1 | **NEITHER** | comp(f) = c(f) in exactly 64 of 128 classes (50.0%) | held ≥ 90%, broken < 50% |
| H275.2 | **NEITHER** | Spearman ρ(comp, c) = 0.62 | held ≥ 0.8, broken < 0.4 |

The distribution splits into two regimes:

- **Isolated minimal circuits (64 classes).** comp = c. The most common pairs are (1, 1) in 36 classes, (2, 2) in 21, (3, 3) in 4 and (4, 4) in 2, plus one class with 17 isolated circuits (17, 17).
- **Merged minimal circuits (64 classes).** Many first layers join along walls into few components. Examples: (2, 1422), (1, 150), (4, 226), (2, 418). The largest ratio is c/comp = 711.
- Overall, comp is 1–4 in all but one class, while c ranges from 1 to 1,422. The median c/comp is 1.5.

**What it means.** CF8's exact form, components = minimal circuits, holds for half of the cost-3 functions and fails badly for the other half.
- Where it fails, a function has many first layers that differ only on its don't-care structure, and these merge into one or two components.
- The topology seems to count something coarser than first-layer pairs: perhaps first layers modulo don't-care moves, which is what wall-crossing identifies. That reading is post hoc and untested.
- As stated, CF8 is neither confirmed nor refuted. Its "minimal program" needs a coarser definition before it can be tested again, and that would be a new spike.
