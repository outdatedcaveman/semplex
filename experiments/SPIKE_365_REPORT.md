# Spike 365: Spike 364 with enough nets

**Date:** 2026-12-30 · **Status:** pre-registered · **Follows:** Spike 364 (all NEITHER).

In Spike 364 the pre-registered gate (≥ 300 qualifying nets per optimizer) failed: 134–138 nets qualified. Below the gate, the descriptive results were γ_GD = 0.090, γ_Adam = 0.169 and γ_AdamW = 0.300.

## Design

Identical to Spike 364 (`experiments/SPIKE_364_REPORT.md`) except:
- 40 seeds per task instead of 10, i.e. 8000 nets per optimizer, so about 540 qualifying nets are expected;
- a new seed, 36500.

The recipe, checkpoints, measures, fit window, gate and R² rule are unchanged.

## Hypotheses

**Unchanged from Spike 364**, including H364.2's direction (Adam slower than GD), even though Spike 364's sub-gate description pointed the other way. They are relabelled:

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H365.1 | GD power law | γ_GD ∈ [0.08, 0.20] | γ_GD < 0.04 or > 0.30 |
| H365.2 | Adam slower than GD | γ_Adam ≤ γ_GD − 0.03 | γ_Adam ≥ γ_GD |
| H365.3 | Weight decay speeds it up | γ_AdamW ≥ γ_Adam + 0.05 | γ_AdamW ≤ γ_Adam |
| H365.4 | Drops accumulate logarithmically under GD | D(t) on log t: slope > 0, R² ≥ 0.8 | slope ≤ 0 |

Outcomes between the bounds are NEITHER.

## Results

(to be filled after the run)
