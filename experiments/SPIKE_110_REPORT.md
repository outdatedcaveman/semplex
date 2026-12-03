# Spike 110: Which geometry of the shared belief state is invariant across learners?

**Date:** 2026-12-03 · **Status:** pre-registered (this commit, before any analysis) · **Follows:** Spike 109 (P233: the GRU belief state is one object up to a rotation). **Gap:** A12.

## Why

A Procrustes rotation with one scale preserves distances, up to that scale. So the invariant content of P233 is the matrix of distances between the learned state centroids.
- The state identity P⊥ predicts all distances equal.
- Structured candidates predict which states sit far apart.

This is a discriminating version of the static test. A uniform distance matrix has no rank order, so it cannot fit by chance.

## Design

- **Data.** Spike 87's saved GRU state centroids: 16 automata × 3 seeds × 2 readouts, fit ≥ 0.99 only. They were collected on 2026-11-20 and never analysed by distance. Automata with m ≥ 5 states are used.
- **Learned distance.** Euclidean distance between state centroids.
- **Candidate distances.**
  - `future`: d(q, q′) = Σ_{k=1..8} 0.7^{k−1} P(outputs differ at step k) under uniform letters, computed exactly on the pair chain (observational distinguishability, Nerode-like).
  - `past`: Jensen–Shannon distance between the distributions of the last 3 letters on arrival in q and in q′ (reachability context; 200,000-step walk).
  - `output`: |O(q) − O(q′)|.
- **Scores.** Spearman correlation over state pairs between learned and candidate distances, per run. Cross-learner consistency is Spearman between the learned distance matrices of different runs of one automaton.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H110.1 | The distance geometry is shared across learners | median cross-run ρ ≥ 0.8 | ≤ 0.4 |
| H110.2 | It is shaped by the future (distinguishability), not the past | median ρ(future) ≥ 0.6 and median [ρ(future) − ρ(past)] ≥ 0.1 | median [ρ(future) − ρ(past)] ≤ 0 |
| H110.3 | …beyond the current output | median [ρ(future) − ρ(output)] ≥ 0.1 | ≤ 0 |

Anything else is *neither*.

## Results

`experiments/results/spike110.json`: 11 automata with m ≥ 5, all fitted runs.

| median Spearman | cross-learner | learned vs future | learned vs past | learned vs output |
|---|---|---|---|---|
| | 0.768 | 0.277 | 0.200 | 0.526 |

Median ρ(future) − ρ(past) = +0.051; ρ(future) − ρ(output) = −0.301.

**Verdicts.**
- H110.1 NEITHER: 0.77, just under 0.8.
- H110.2 NEITHER.
- H110.3 BROKEN.

**Reading.**
- The learned distances between states are largely shared across seeds and readouts (0.77). They are organised mainly by the *current output*: states with different outputs sit far apart.
- Future distinguishability adds nothing beyond the output split; past context even less.
- So the transportable belief state of P233 is not a metric copy of the observational (Nerode) geometry. Learners must separate all states (they transfer exactly), but the scale of the separation follows the output, the term the loss acts on directly.
- This mirrors C45′ (P223, the output vector leads) and P224: the *identity* of the state is invariant across learners, its *metric* only partly.
