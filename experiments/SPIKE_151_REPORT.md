# Spike 151: Are the misses over-linear? The disputed bits against a linear fit of the seen cells

**Date:** 2026-12-05 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 148 (P272: misses are not local minima of cost; exploratory: on the bit that would make a miss cheaper, the miss contradicts its seen neighbours 96% of the time). **Gaps:** A3, E2.

## Why this test

Spike 148 suggests the flow's misses extrapolate the seen cells globally, threshold-like, rather than locally. The simplest global extrapolation is a single linear threshold fitted to the seen cells. The flow's units are threshold-like and its early dynamics follow the global Chow (correlation) direction (P248). So the hypothesis is: on disputed bits, the miss takes the value a linear fit of the seen cells gives, and tasks where that linear fit disagrees with every minimum-cost completion are where misses happen.

## Design

- **Data.** Spike 139's frozen runs and exact n = 4 costs.
- **Linear fit.** L2-regularised logistic regression (λ = 1e-3, Newton, 50 iterations) of the seen labels on [x; 1], with x ∈ {±1}⁴. Its sign on each held-out input is the linear prediction.
- **Disputed bits.** As in Spike 148: for each missed flow run, the held-out bits whose single change gives a cheaper completion.
- **Linear-conflict task.** A task where, on at least one held-out input, the linear prediction differs from *every* minimum-cost completion.
- **Measures:**
  - `disputed_linear`: the share of disputed bits where the miss's value equals the linear prediction;
  - flow miss rate on linear-conflict tasks vs other tasks;
  - exploratory: overall agreement of the flow majority, and of the minimum-cost completions, with the linear prediction on held-out bits.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H151.1 | On disputed bits the miss follows the linear fit | `disputed_linear` ≥ 0.70 | ≤ 0.50 |
| H151.2 | Linear-conflict tasks are where misses happen | miss rate on linear-conflict tasks ≥ 2 × the rate on other tasks | ≤ 1.2 × |

Anything else is *neither*. **Guard:** fewer than 10 linear-conflict tasks → H151.2 NO VERDICT.

**Pre-stated reading.**
- **Both held:** the flow's selection is "minimum circuit cost, except where a global linear extrapolation of the seen cells contradicts it, in which case it follows the linear fit on those inputs". A theorem would combine two terms: the first-order (Chow / linear) term the flow starts from, and the circuit term it moves toward.
- **H151.1 broken:** the misses' global extrapolation is not the linear one; some other early structure (several units at once) sets it.

## Commands

```
python -m experiments.spike151 analyse
```

## Results

`experiments/results/spike151.json` (computed from Spike 139's frozen runs).

| measure | value |
|---|---|
| disputed bits (over 128 missed runs) | 128 |
| share where the miss equals the linear prediction | **0.367** |
| linear-conflict tasks | 11 of 200 |
| flow miss rate: conflict vs other tasks | **0.873 vs 0.085** (ratio 10.3) |
| agreement with the linear prediction on held-out bits: flow majority / minimum-cost completions (exploratory) | 0.768 / 0.618 |

### Verdicts

- **H151.1 BROKEN.** On disputed bits the miss takes the linear fit's value only 36.7% of the time (bar ≥ 0.70, broken ≤ 0.50). The misses are not a simple linear extrapolation.
- **H151.2 HELD.** Where the linear fit of the seen cells contradicts every minimum-cost completion, the flow misses 87% of the time, against 8.5% elsewhere (ratio 10.3, bar 2). The guard passes at 11 tasks (minimum 10).

### What this means

- **A conflict between the first-order (linear) structure of the seen cells and the minimum circuit predicts the misses.** On the 11 conflict tasks, about 48 of the 128 misses occur at a rate of 87%. The flow cannot reconcile the linear trend with the cheapest circuit, and stops elsewhere.
- **But the miss is not the linear answer on the disputed bit.** It resolves the conflict in a third way: neither the linear value nor the cheaper circuit's value.
- **Overall the flow is more linear than the minimum circuit** (exploratory: 0.77 vs 0.62 agreement with the linear fit). This fits the mechanism's origin in the Chow direction (P248): the flow starts from the first-order statistics and moves toward circuit structure.
- **For a theorem:** a two-term statement remains viable. The completion is minimum cost unless the seen cells' linear trend conflicts with every minimum-cost completion. The conflict term identifies where it fails (10×), but does not yet say what the flow then picks. Kernel-flag (P267) and linear-conflict tasks can now be compared as rival predictors of where the misses fall.
- **Limits.** n = 4, 11 conflict tasks.
