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

`experiments/results/spike148.json` (computed from Spike 139's frozen runs; no raw files).

| measure | value | chance |
|---|---|---|
| missed flow runs | 128 | |
| missed runs ending at a local minimum of cost | **0.188** | 0.352 |
| missed nets ending at a local minimum | 0.184 | |
| missed runs in the downhill set of the kernel completion | **0.023** | 0.009 |
| kernel-trapped tasks | 4 of 200 | |
| miss rate: trapped vs other tasks | 0.85 vs 0.11 (ratio 7.5) | |

**Exploratory (not pre-registered).** For each missed run and each held-out bit where a single change gives a cheaper completion, the miss's value is compared with the majority label of the bit's *seen* Hamming neighbours. Over 105 such bits (23 ties excluded), the miss takes the value **against** the neighbour majority 96.2% of the time; the cheaper completion follows it.

### Verdicts

- **H148.1 BROKEN.** Only 18.8% of missed runs end at a local minimum of circuit cost, *below* chance (35.2%). Nets: 18.4%.
- **H148.2 BROKEN.** 2.3% of misses lie downhill from the kernel's completion (bar 0.70, broken ≤ 0.30).
- **H148.3 NO VERDICT.** Only 4 tasks are kernel-trapped (guard: 10). On those 4 the miss rate is 0.85, against 0.11 elsewhere.

### What this means

- **The misses are not local minima of cost.** Four in five sit one bit away from a cheaper completion, more often than a random non-minimal completion would. The flow does not descend circuit cost, locally or from the kernel. Its 87% minimum-cost rate (P262) is a correlation between what the flow selects and circuit cost, not a descent on cost.
- **Exploratory:** the bit that would make a miss cheaper is the bit where the miss *disagrees* with the seen neighbours. The flow's errors are therefore not local-smoothness (kernel-like) errors. They override the local neighbourhood, which fits a global, threshold-like extrapolation of the seen data that the cheaper circuit does not share.
- **For a theorem:** the pre-stated reading applies, and the cost landscape over completions is the wrong frame for the misses. Three forms are now refuted at n = 4:
  - unconditional minimum cost (P267);
  - a kernel fixed point (P268);
  - local descent in cost from the kernel (this spike).
- The surviving description is the mechanism itself: residual-driven local correlation of threshold-like units, whose completions coincide with minimum cost 87% of the time. The misses look like *over-linear* extrapolations. The next test is whether the miss value matches the best single threshold unit fitted to the seen cells.
