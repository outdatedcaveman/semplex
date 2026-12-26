# Spike 201: Does completion pass through a frequency phase before a meaning phase?

**Date:** 2026-12-09 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 183 (P313: at the end of training, GRUs complete an unseen state toward fewer meanings, against a 60–85% majority, in 70% of case-seeds) and Chan, Huang, Elazar & Geiger (arXiv 2611.16882: LMs learn comparisons in phases: frequency first, then position, then the correct rule). **Gaps:** F3, A12.

## Why this test

If Chan et al.'s phase structure is general, the preference for fewer meanings (P313) should be *preceded* by a frequency phase, in which the hidden state takes the majority output. If instead meaning-minimisation holds from early on, simplicity over meanings is not a late refinement of statistics but the learner's default.

## Design

- **Cases.** Spike 183's 30 constructed cases, in which the fewer-meanings and majority completions conflict by construction.
- **Learner.** One GRU-64 per case, with Spike 176's masked recipe (3,000 steps; loss masked at the hidden state q*), seed 20,100 + j.
- **Snapshots.** Steps 30, 100, 300, 1,000 and 3,000. At each, the completion is the majority prediction at q* on 200 fixed fresh sequences, and accuracy on observed states is recorded.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H201.1 | A frequency phase: early completions follow the majority | at step 300, share choosing the majority output ≥ 0.60 | ≤ 0.40 |
| H201.2 | A transition toward fewer meanings | share choosing fewer meanings rises from step 300 to 3,000 by ≥ 0.20 | does not rise (≤ 0) |

Anything else is *neither*. Accuracy on observed states is reported at each snapshot (by step 300 the learner may not yet fit).

## Commands

```
python -m experiments.spike201 run K/N
python -m experiments.spike201 analyse
```
