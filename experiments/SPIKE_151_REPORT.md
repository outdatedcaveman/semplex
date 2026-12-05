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

(to be filled after the run)
