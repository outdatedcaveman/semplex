# Spike 148: The revised theorem form: are flow endpoints local minima of circuit cost, reached from the kernel's completion?

**Date:** 2026-12-05 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 143 (P267: misses are kernel-flagged, one cost level up, about one bit from a minimum) and Spike 144 (P268: no kernel-level fixed point). **Gaps:** A3, E2.

## Why this test

Spikes 143–144 ruled out two theorem forms. The candidate that remains is a **local** statement: the flow ends at a completion that is a local minimum of circuit cost under single-bit changes on held-out inputs, and it reaches the local minimum that lies downhill from where the initial kernel points. If true, the misses are local minima that are not global ones, and the kernel decides which basin a run falls into. This can be checked exhaustively on Spike 139's runs, with no new training.

## Design

- **Data.** Spike 139's frozen runs (200 tasks; flow at 300 steps, 5 seeds; nets, 10 seeds), exact n = 4 costs, and the kernel completion of Spike 143 (`spike36.kpred` with `ntk(4, "tanh")`).
- **Definitions** (per task, over its 16 completions; neighbours differ in exactly one held-out bit):
  - *local minimum*: no neighbour has strictly lower cost;
  - *downhill set* R(k) of a completion k: all local minima reachable from k by paths of single-bit changes that strictly lower cost at every step (R(k) = {k} when k is itself a local minimum);
  - *kernel-trapped task*: R(kernel completion) contains no global minimum.
- **Chance levels:** the share of local minima among a task's non-minimal completions; the share of a task's non-minimal completions that lie in R(kernel completion).
- **Measures:**
  - `missed_localmin`: the share of missed flow runs (cost > m*) that end at a local minimum;
  - `missed_in_R`: the share of missed flow runs whose completion is in R(kernel completion);
  - the flow miss rate on kernel-trapped tasks vs other tasks.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H148.1 | Misses are local minima of cost | `missed_localmin` ≥ 0.90 | ≤ chance + 0.10 |
| H148.2 | Misses lie downhill from the kernel's completion | `missed_in_R` ≥ 0.70 | ≤ 0.30 |
| H148.3 | Kernel-trapped tasks predict the misses | miss rate on kernel-trapped tasks ≥ 3 × the rate on other tasks | ≤ 1.5 × |

Anything else is *neither*. **Guard:** if fewer than 10 tasks are kernel-trapped, H148.3 gets NO VERDICT.

**Pre-stated reading.**
- **All held:** the theorem target is "the flow descends circuit cost locally from the kernel's completion". The Occam law is then a local-descent law with a kernel-chosen start, which accounts for both the 87% and the 13% at n = 4.
- **H148.1 held, H148.2 broken:** misses are local minima, but not the kernel's. Some other early state chooses the basin.
- **H148.1 broken:** misses are not even locally minimal, so the cost landscape over completions is the wrong frame for the misses.

## Commands

```
python -m experiments.spike148 analyse
```

## Results

(to be filled after the run)
