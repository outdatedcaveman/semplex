# Spike 260: Training noise as selection temperature, and an error threshold (after Giaffar, …, Szathmáry, PNAS 2026)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** `research/CATEGORICAL_FRAMEWORK.md` §7. In Darwinian neurodynamics, replication noise moves populations from memory, through evolution, to an error catastrophe. In the law, noise should act as temperature.

## Design

- **Training:** Spike 224's GD setting (200 n = 4 tasks × 10 seeds, width 32, lr 0.3, centred output, logistic, init seed 22_400), with isotropic Gaussian noise √(2·lr·T)·N(0, 1) added to every parameter at every step (Langevin).
- **Arms:** T ∈ {10⁻⁵, 10⁻⁴, 10⁻³, 10⁻², 10⁻¹}, numpy noise seed 26_000; 4,000 steps.
- **Measured per arm:** fit rate, and β of the path-norm law, computed on fitted nets for arms with fit ≥ 50%.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H260.1 | Noise lowers sharpness (β as inverse temperature) | β strictly decreasing in T across the arms with fit ≥ 50% (at least 3 such arms) | Any adjacent increase > 0.05 |
| H260.2 | Error threshold: a sharp collapse of retained data | Between some adjacent pair of T values, fit drops from ≥ 0.90 to ≤ 0.50 | Fit never falls below 0.50, or every adjacent drop is < 0.20 (gradual) |

Anything between the bounds is NEITHER.

**Reported, without a verdict:** the slope of log β against log T.
