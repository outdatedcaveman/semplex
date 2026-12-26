# Spike 149: The crossover between the flow and the kernel: an α sweep under gradient descent

**Date:** 2026-12-05 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 145 (P269: under GD, nets at α = 100 are their linearisation, 0.997; at α = 1 the flow wins). **Gap:** A3 (the regime map).

## Why this test

Spike 145 established the two ends: the flow at α = 1, the kernel at α = 100. A regime map needs the middle. Three questions:
- Is the transition monotone?
- Where does it sit, in terms of how far the first layer moves?
- Is there an intermediate regime that **neither** account covers?

The third is the one that could break the map.

## Design

- **Arms.** Spike 145's procedure, unchanged (`spike145.train`: width 32, tanh, plain GD step 0.3/α², 4,000 steps, centred output scaled by α, 10 seeds, seed 14,500 + offset; the linearised run is simulated per net). New α ∈ {3, 10, 30}. The α = 1 and α = 100 arms are Spike 145's frozen raw outputs, reused.
- **Measures, per α:**
  - `agree_model` (the reduced flow, Spike 137's width-32 outputs);
  - `agree_lin` (each net against its own linearised run);
  - `ceiling`;
  - `move` (median relative first-layer movement) and the movement ratio to α = 1.
- **Crossover α\*:** where d(α) = `agree_lin − agree_model` changes sign, interpolated linearly in log α between the bracketing grid points. The movement ratio at α\* is interpolated the same way, in log space.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H149.1 | The transition is monotone | across α = 1, 3, 10, 30, 100, `agree_lin` never drops and `agree_model` never rises by more than 0.005 between neighbours | either reverses by > 0.02 somewhere |
| H149.2 | The crossover sits at moderate feature movement | movement ratio at α\* in [0.05, 0.5] | outside [0.02, 0.8], or no sign change |
| H149.3 | No gap: at every α one of the two accounts is near the ceiling | min over α of max(`agree_lin`, `agree_model`)/`ceiling` ≥ 0.95 | ≤ 0.90 |

Anything else is *neither*.

**Pre-stated reading.**
- **All held:** a two-regime map with a located crossover and no uncovered middle.
- **H149.3 broken:** there is an intermediate regime where nets are neither their linearisation nor the flow. That would be the next thing to explain, for example features that move but whose readout co-adapts in a way the exact-readout flow misses.

## Commands

```
python -m experiments.spike149 run
python -m experiments.spike149 analyse
```

## Results

`experiments/results/spike149.json`; raw outputs in `spike149_raw/` (α = 3, 10, 30); α = 1 and 100 are Spike 145's. Every net fit in every arm.

| α | movement ratio | flow | own linearisation | seed ceiling | lin − flow |
|---|---|---|---|---|---|
| 1 | 1.000 | **0.931** | 0.906 | 0.955 | −0.024 |
| 3 | 0.446 | 0.889 | **0.941** | 0.928 | +0.052 |
| 10 | 0.152 | 0.864 | **0.975** | 0.918 | +0.112 |
| 30 | 0.051 | 0.860 | **0.991** | 0.917 | +0.131 |
| 100 | 0.015 | 0.860 | **0.997** | 0.917 | +0.138 |

Crossover: α\* ≈ 1.42, at a movement ratio of ≈ 0.77.

### Verdicts

- **H149.1 HELD.** Agreement with the linearisation rises at every step, and agreement with the flow never rises (largest reversals 0.000 and −0.007).
- **H149.2 NEITHER.** The crossover sits at a movement ratio of 0.77: outside the predicted [0.05, 0.5], inside the non-broken range [0.02, 0.8].
- **H149.3 HELD.** At every α one account reaches at least 97.4% of the ceiling (lowest at α = 1).

### What this means

- **Under plain GD the regime map is monotone and has no uncovered middle.** The crossover comes much earlier than predicted. At α = 3 the first layer still moves 45% as far as at α = 1, yet the net is already closer to its own linearisation than to the flow.
- So, with GD, the flow is the account only for nets that learn features strongly, near α = 1. Strongly feature-learning nets (AdamW, P256–P261) are where the flow sits at the ceiling.
- **Caveat on the comparison.** The two predictors are not symmetric. The linearised prediction is computed *per net*, from that net's own initialisation. The flow and the ceiling predict only the *task-level majority* of other seeds. This is why `lin / ceiling` exceeds 1 for α ≥ 3, and it favours the kernel side of the crossover. A seed-matched flow (started from each net's own initialisation) would be the fair comparison. It was not part of this pre-registration, and the same caveat applies to P269.
