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

`experiments/results/spike172.json`; raw outputs in `spike172_raw/` (one file per automaton; 32 GRUs trained with 5 snapshots each).

Medians over 16 automata:

| step | ρ_sem | ρ_syn | ρ_within | unpaired alignment accuracy |
|---|---|---|---|---|
| 100 | 0.333 | 0.280 | 0.394 | **1.00** |
| 300 | **0.801** | 0.210 | 0.401 | 1.00 |
| 1,000 | 0.822 | 0.196 | 0.424 | 1.00 |
| 3,000 | 0.825 | 0.177 | 0.430 | 1.00 |
| 6,000 | 0.825 | 0.174 | 0.430 | 1.00 |

### Verdicts

- **H172.1 HELD.** In 16/16 automata, ρ_sem at step 1,000 is at least 80% of its final value. The median reaches 97% of its final value by step 300.
- **H172.2 NEITHER.** The syntactic residue within meanings barely changes after step 1,000 (median gain +0.003; held ≥ +0.10, broken ≤ 0).
- **H172.3 HELD.** Unpaired cross-seed alignment is already perfect at step 1,000. In fact it is perfect at step 100.

### What this means

- **Meaning comes first, and fast.** The semantic metric forms in the first few hundred steps (ρ_sem 0.33 → 0.80 between steps 100 and 300), long before training ends. Syntactic recency falls in the same window (0.28 → 0.21) and keeps falling.
- **The cross-learner structure is shared from the very start of learning.** Two GRUs can be aligned perfectly without pairs as early as step 100, when the semantic correlation is still only 0.33. Whatever coarse structure exists at that point is already common to both learners and identifies every state.
- **The syntactic residue is not a late refinement.** It is present from step 100 at nearly its final level (0.39 → 0.43). So the developmental picture is not "semantics, then syntax". It is a semantic frame forming quickly on top of a syntactic trace that is there throughout. This only partly matches Kim's "shared early, own refinement later" on real LMs. The shared part appears early here too, but the learner-specific part is not a later addition.
- **Limits.** Snapshots are coarse (5 points). GRUs only.
