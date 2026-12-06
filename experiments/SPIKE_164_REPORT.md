# Spike 164: Is the path-dependent quarter decided early? Flow states over time on the tasks the path norm misses

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 160 (P287: no static refinement explains the ~24% of n = 4 tasks where the minimum-path-norm completion is not the nets' choice) and Spike 144 (flow completions recorded at t = 0, 30, 100, 300). **Gaps:** A3, E2.

## Why this test

If the missing quarter is path-dependent, the information that decides it must exist in the dynamics. The flow, which reproduces the nets, should then carry it. The question is *when*:
- already at initialisation (t = 0, kernel-like);
- early (t = 30, 100);
- or only at the end.

The answer sets what a dynamic theory of the remainder must track.

## Design

- **Data (frozen, no new runs).**
  - Spike 144's `rec.json`: flow outputs on all 16 inputs at t ∈ {0, 30, 100, 300}, for Spike 139's 1,000 runs.
  - Spike 139's nets.
  - Spike 155's LP completions.
- **LP-miss tasks.** Tasks where the LP completion is not the nets' modal completion (about 47 of 200).
- **Predictors of the nets' modal completion:** the flow majority completion at time t (over its 5 runs, held-out inputs only), for t ∈ {0, 30, 100, 300}.
- **Measure.** `match_t`: on LP-miss tasks, the share where the flow majority at t equals the nets' mode. Ties on a bit count ½, multiplicatively. The same is reported on LP-hit tasks.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H164.1 | The flow carries the path-dependent information | on LP-miss tasks `match_300` ≥ 0.60 | ≤ 0.30 |
| H164.2 | It is decided early | on LP-miss tasks `match_30` ≥ 0.50 | ≤ 0.25 |
| H164.3 | It is not already in the initial kernel | on LP-miss tasks `match_0` ≤ `match_300` − 0.20 | `match_0` ≥ `match_300` |

Anything else is *neither*.

**Pre-stated reading.**
- **All held:** the quarter the static norm misses is decided early by the flow, and not at initialisation. A dynamic theory should target the early feature-learning phase (steps 30–100; cf. P246, P247).
- **H164.1 broken:** even the flow does not carry this information. The nets' choice on these tasks rests on ingredients the flow lacks (Adam, readout co-training; cf. P288).

## Commands

```
python -m experiments.spike164 analyse
```

## Results

(to be filled after the run)
