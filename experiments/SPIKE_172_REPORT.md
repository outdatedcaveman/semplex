# Spike 172: Does meaning come first? Emergence of the semantic metric and the syntactic residue over training

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 167–171 (P294–P298: gated learners embed the shortest-separation Nerode metric, with a syntactic residue within meanings). **Gaps:** A12; the unification line. **Source:** Ryan Kim, "Plato's Key Over Training" (ryankim.me/blog/plato-key; Pythia and Olmicro checkpoints): language models learn a *shared* fact key early, then refine their *own*.

## Why this test

Kim's result on real language models matches a two-phase picture: first a shared structure, then learner-specific refinement. In our terms, a natural hypothesis follows:
- the **semantic metric** (shared across learners, alignable without pairs: Spike 171) forms *early*;
- the **syntactic residue** within meanings (learner-specific, the history trace) is a *later* refinement.

If so, meaning is acquired first and surface form after. That would be a developmental form of the unification thesis: syntax is built *within* an already-formed semantic frame.

## Design

- **Automata.** Spike 87's 16.
- **Learners.** For each automaton, two GRU-64s trained with Spike 109's recipe (Adam lr 0.003, cosine schedule, 6,000 steps, batch 64, length 30), seeds 17,200 + id and 17,250 + id. Snapshots at steps {100, 300, 1,000, 3,000, 6,000}.
- **Per snapshot:**
  - ρ_sem, ρ_syn, ρ_within (Spike 169's measures, on seed a; probe seed 16,800 + id);
  - cross-seed **unpaired** alignment accuracy (Spike 171's exact Gromov–Wasserstein between the two seeds' centroid geometries at the same step).
- **Summary:** for each measure, its value at step 1,000 relative to its final value.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H172.1 | The semantic metric forms early | ρ_sem at step 1,000 ≥ 80% of its final value in ≥ 12/16 automata | in ≤ 8/16 |
| H172.2 | The syntactic residue is a later refinement | median over automata of (final ρ_within − ρ_within at 1,000) ≥ +0.10 | ≤ 0 |
| H172.3 | The cross-learner shared structure is in place early | median unpaired alignment accuracy at step 1,000 ≥ 0.8 × median final accuracy | ≤ 0.5 × |

Anything else is *neither*.

## Commands

```
python -m experiments.spike172 run K/N
python -m experiments.spike172 analyse
```

## Results

(to be filled after the run)
