# Spike 167: The geometry of meaning: is the distance between learned states semantic (Nerode) or syntactic (recency)?

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 109–118 (P233: learners share the belief state up to rotation; P237, P244: they also keep a finer history trace of recent letters). **Gaps:** A12; the programme's syntax–semantics unification thesis.

## Why this test

For automata, syntax and semantics are tied by a theorem. By **Myhill–Nerode**, two prefixes reach the same minimal state (syntax) exactly when no continuation tells them apart (semantics). The tie also has a *graded* form. Two different states are *semantically far* when a short continuation separates them, and *near* when only a long one does: the Nerode depth k(q, q′) is the length of the shortest distinguishing continuation.

If a learner's representation is organised by meaning, the distance between its hidden states should follow this semantic grading. If it is organised by the surface form of the input, the distance should follow **syntactic recency**: how many of the last letters two prefixes share.

The learners are known to carry both: the shared belief state (semantic) and a history trace (syntactic, P244). The question is how the geometry divides between them. The unification view predicts that semantics organises the geometry *between* meanings, while syntax persists only *within* a meaning.

## Design

- **Learners.** Spike 113's saved GRUs (`gru_a`) for Spike 87's 16 automata (GRU-64).
- **Data.** 300 random sequences of length 30 per automaton (seed 16,700 + id), using all letters including the stay letter. Hidden states and true states are recorded at positions 5–29.
- **Semantic distance.** k(q, q′):
  - 0 if the outputs differ;
  - otherwise the length of the shortest input word after which the outputs differ, found by BFS on state pairs;
  - ∞ if the states are equivalent.
  - The semantic distance is d_sem = 2^(−k), with d_sem = 0 for equivalent states.
- **Syntactic distance.** The number of mismatches among the last 3 letters of two prefixes (0–3).
- **Measures, per automaton:**
  - ρ_centroid: Spearman between centroid distances ‖μ_q − μ_q′‖ and d_sem over pairs of distinct states (automata with ≥ 4 states);
  - over 5,000 random pairs of positions, Spearman of hidden distance with d_sem (ρ_sem) and with the recency mismatch (ρ_syn);
  - ρ_within: within pairs in the same true state (d_sem = 0), the Spearman of hidden distance with the recency mismatch.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H167.1 | Between meanings, the geometry is semantic | ρ_centroid ≥ 0.5 in ≥ 60% of eligible automata | median ρ_centroid ≤ 0.2 |
| H167.2 | Semantics organises the geometry more than syntax | ρ_sem > ρ_syn in ≥ 12 of 16 automata | in ≤ 8 of 16 |
| H167.3 | Syntax persists within a meaning | median ρ_within ≥ 0.3 | ≤ 0.1 |

Anything else is *neither*.

**Pre-stated reading.**
- **All held:** the learned geometry is a graded Myhill–Nerode structure. Distances between meanings follow how soon they can be told apart, and the syntactic trace lives inside each meaning. The representation unifies syntax and semantics hierarchically: semantics as the coarse metric, syntax as the fine structure.
- **H167.2 broken:** the geometry is mainly syntactic (recency), and meaning is carried by a readout on top of a syntactic code.

## Commands

```
python -m experiments.spike167 run
python -m experiments.spike167 analyse
```

## Results

`experiments/results/spike167.json`; raw outputs in `spike167_raw/rows.json`. 16 automata; 15 have at least 4 visited states.

| measure | value |
|---|---|
| centroid distance vs semantic (Nerode) distance: share of automata with ρ ≥ 0.5 | **0.80** (median ρ 0.744) |
| hidden distance vs semantic distance, median ρ_sem | **0.813** |
| hidden distance vs syntactic recency, median ρ_syn | 0.193 |
| automata where ρ_sem > ρ_syn | **16 / 16** |
| within one meaning: hidden distance vs recency, median ρ_within | **0.467** |

### Verdicts

- **H167.1 HELD.** In 80% of automata, the distances between learned state centroids follow the graded Nerode distance (ρ ≥ 0.5; median 0.744).
- **H167.2 HELD.** In every automaton, semantic distance predicts hidden-state distance far better than syntactic recency (median 0.81 vs 0.19).
- **H167.3 HELD.** Within a single meaning (same minimal state), hidden distance follows syntactic recency (median ρ 0.47).

### What this means

- **The learned representation is a graded Myhill–Nerode structure.** How far apart two learned states are is set by *how soon their meanings can be told apart*: the length of the shortest continuation that separates them. Their surface form barely matters (ρ 0.19).
  - This is a quantitative, graded extension of the Myhill–Nerode theorem to what learners actually build. Myhill–Nerode identifies states with semantic classes; the learned *metric* also respects the semantic *distance* between classes.
- **Syntax lives inside meaning.** Within a semantic class, the residual geometry is syntactic: the recency trace of P244. The representation is hierarchical:
  - semantics fixes the coarse metric;
  - syntax fills in the fine structure within each meaning.
  This is the unification thesis in measurable form. Syntax and semantics are not independent levels: the syntactic code is organised *by* the semantic metric, and carries syntactic detail only where semantics is silent.
- **This is new relative to the literature tested here.** The probing and belief-state literature (P233, NextLat) asks whether the semantic state can be *read out*. This result says the semantic metric *organises* the geometry, and puts the syntactic remainder in its place.
- **Limits.**
  - GRU-64 learners only; Spike 87's 16 small automata.
  - Semantic distance graded by 2^(−k).
