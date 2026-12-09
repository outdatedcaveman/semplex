# Spike 205: The early frequency phase, re-tested with snapshots at steps 10–300

**Date:** 2026-12-09 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 201 (P331: completion followed the majority output in 70% of cases at step 30 and favoured fewer meanings by step 300, but the pre-registered window, step 300, missed the phase) and Chan et al. (arXiv 2611.16882). **Gaps:** F3, A12.

## Design

- **Cases.** Spike 183's 30 conflict cases.
- **Learner.** Spike 201's masked GRU recipe, but 300 steps (cosine schedule over 300), 3 seeds per case (20,500 + 10·j + s): 90 case-seeds.
- **Snapshots.** Steps 10, 20, 30, 50, 100, 300.
- **Completion.** The majority prediction at q* on 200 fixed fresh sequences.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H205.1 | A frequency phase early in training | at step 20, share of case-seeds choosing the majority output ≥ 0.60 | ≤ 0.40 |
| H205.2 | A transition to fewer meanings | share choosing fewer meanings rises from step 20 to 300 by ≥ 0.20 | ≤ 0 |

Anything else is *neither*. Observed-state accuracy is reported at each snapshot.

## Commands

```
python -m experiments.spike205 run K/N
python -m experiments.spike205 analyse
```
