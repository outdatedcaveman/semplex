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

(to be filled after the run)
