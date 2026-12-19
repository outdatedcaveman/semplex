# Spike 269: the soft Kan extension over the continuous dictionary (follows Spike 266)

**Date:** 2026-12-19 · **Status:** pre-registered (this commit, before any sampling on the spike's tables) · **Follows:**
- Spike 266 (P404, NEITHER on both hypotheses): the soft extension over Codex's *integer* two-gate descriptions selected β = 0 (pure counting) in both arms. P404 named the next step: the integer gate cost is the wrong minimising cost, so the soft extension should run over the continuous dictionary whose tropical limit is the path-norm LP (P346, Spike 155).

## The soft extension in a continuous dictionary

**Dictionary.** A fixed set of units φⱼ on the 16 cells of the 4-cube, plus a bias column (cost 1). Each learner arm gets its own dictionary:
- **tanh:** Spike 155's dictionary(100). There are 100 random directions u on S⁴, and units tanh(r·u·x̃) at r ∈ {1, 2, 4, 8} with cost r (400 units).
- **ReLU:** 200 random directions on S⁴ (seed 26_901), units max(0, u·x̃) with cost 1.

**Realisation.** Output weights a realise the function f when every cell x has margin y_f(x)·(Φa)(x) ≥ β.

**Soft extension:**

Z_β(f) = ∫ 1[margins of f ≥ β] · exp(−Σⱼ cⱼ|aⱼ|) da.

This is the semiring ([0, ∞), +, ×) Kan extension of the cost along the realisation map. A margin of β under a unit-scale Laplace prior is the same as a margin of 1 at inverse temperature β, because the measure is homogeneous. So β is the temperature:
- **β = 0:** Z₀(f) is the Laplace measure of f's sign cone, the solid angle of the parameter-space cone that realises f. This is *counting* in the continuous dictionary.
- **β → ∞:** log Z_β(f) ≈ −β·LP(f), with LP(f) the minimum weighted ℓ₁ path norm at margin 1. This is the tropical minimum (P346).

**Prediction for table t (held cell 0):**

p_β(t) = Z_β(t+1) / (Z_β(t) + Z_β(t+1)) = P[z₀ ≥ β] / (P[z₀ ≥ β] + P[z₀ ≤ −β]).

Here a is drawn from the Laplace prior restricted to the 15 seen cells' margin constraints.

**Estimator.** Exact-conditional Gibbs sampling. Each coordinate's conditional is a truncated Laplace on an interval.
- 40 chains per table, started at the LP solution at margin 1.001β + 10⁻³; 150 burn-in sweeps, then 150 kept sweeps.
- z is recomputed every sweep, and constraint tolerance is 10⁻⁹.
- Seeds are 26_910 + 10·i (+1 for ReLU).
- The mean absolute gap between the first-half and second-half estimates is reported as a mixing diagnostic.

**Data:**
- Codex's frozen spikes 121301 (64 pairs, for selection) and 121302 (78 pairs, for test), with Spike 266's eligibility rule and targets: the observed shift in fraction of ones at the held cell, per arm.
- Predicted shift: p_β(b) − p_β(a). No learner is refitted.

**Temperature grid:** β ∈ {0, 0.25, 0.5, 1, 2, 4}. β*_arm minimises the MAE on 121301 and is then tested on 121302. The ends are β = 0 and β = 4.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H269.1 | An intermediate temperature beats both ends on held-out pairs | In both arms, MAE(β*) ≤ min(MAE(0), MAE(4)) − 0.005 on 121302 | In either arm, MAE(β*) > min(MAE(0), MAE(4)) |
| H269.2 | The continuous dictionary beats the integer one | In both arms, held-out MAE(β*) ≤ Spike 266's held-out MAE at its β* − 0.005 | In both arms it is higher |
| H269.3 | Tanh sits nearer counting than ReLU | β*_tanh < β*_relu | β*_tanh > β*_relu |

Anything between the bounds is NEITHER.

**Reported, without verdicts:**
- Codex's P (tanh-dictionary path cost) and Z (zero shift) on the same held-out pairs: tanh 0.244 / 0.299, ReLU 0.211 / 0.231.
- Spike 266's held-out best: tanh 0.235, ReLU 0.252.

**Pre-run fixes, made on 20 tables at 8 sweeps with no comparison to any target:**
- Incremental z drift and near-zero coefficients produced overflow. Fixed by refreshing z every sweep, a 10⁻⁸ coefficient threshold, a 10⁻⁹ tolerance, and a strictly interior LP start.
- Chains and sweeps were set to fit about 2 hours of CPU.
