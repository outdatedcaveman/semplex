# Spike 365: Spike 364 with enough nets

**Date:** 2026-12-30 · **Status:** answered (HELD ×3, BROKEN ×1) · **Follows:** Spike 364 (all NEITHER).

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

Run on 2026-12-30 from the pre-registration commit (499197b). Results: `experiments/results/spike365.json`; raw trajectories in `experiments/results/spike365_raw/`. Fitted fractions at step 25,600: 99.98 % (GD), 99.89 % (Adam), 99.91 % (AdamW).

**Gate met:** 569 (GD), 554 (Adam) and 559 (AdamW) qualifying nets.

| optimizer | γ | R² | mean log share at step 400 → 25,600 | drop fraction at 25,600 | drop-curve R² |
|---|---|---|---|---|---|
| GD | **0.089** | 0.993 | −2.69 → −3.07 | 1.00 % | 0.913 |
| Adam | **0.163** | 0.995 | −2.95 → −3.63 | 0.97 % | 0.967 |
| AdamW (wd 0.003) | **0.281** | 0.984 | −2.97 → −4.16 | 1.63 % | 0.996 |

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H365.1 | **HELD** | γ_GD = 0.089 | ∈ [0.08, 0.20] |
| H365.2 | **BROKEN** | γ_Adam − γ_GD = +0.074 | broken: γ_Adam ≥ γ_GD |
| H365.3 | **HELD** | γ_AdamW − γ_Adam = +0.118 | ≥ 0.05 |
| H365.4 | **HELD** | drop slope +0.0023 per unit log t, R² 0.913 | slope > 0, R² ≥ 0.8 |

## What this means

- **Unsupported weight share is a power law in training time,** under every optimizer: R² ≥ 0.98 over a 64-fold range of steps. Spike 364 gave the same exponents on independent seeds (0.090, 0.169, 0.300).
  - The GD exponent is 0.09, lower than the 0.12–0.14 extrapolated from Spike 363's early steps, but inside the band.
- **Adam shrinks unsupported share faster than GD,** nearly twice as fast. This refutes H365.2, which was inferred from P543 (GD gives the stronger post-fit razor).
  - Yet the two optimizers drop variables after step 400 at the same rate (1.00 % vs 0.97 %).
  - So the share decay rate alone does not set the razor. Where a net's unseen cells sit relative to the sign threshold matters as well.
  - The weaker Adam razor of P543 must come from something other than slower shrinking: for example, Adam fitting with larger unsupported weights to begin with (its step-400 share is lower, −2.95 vs −2.69), or its ℓ∞-type geometry.
- **Weight decay adds about +0.12 to γ** and raises the late drop rate by 60 %, the expected direction.
- **Late drops accumulate logarithmically in t, but they are rare:** about 1 % of nets per 64-fold increase in steps. Most drops happen before step 400 (Spike 363).
- **Limitations.** n = 4, width 8, one lr per optimizer, one weight-decay value. Path-norm share is one measure. γ was fitted on the mean log share over nets, not per net.
