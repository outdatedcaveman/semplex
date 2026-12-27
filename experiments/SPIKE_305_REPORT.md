# Spike 305: the ReLU codimension law (Theorem 8), by importance sampling

**Date:** 2026-12-27 · **Status:** answered (pre-registered in a9588a2; verdicts below) · **Follows:** Theorem 8 (P485), Spikes 300–301 (P481, P484).

## Question

Theorem 8 (paper proof) says that for one-hidden-layer ReLU networks under a uniform box prior, log P_u(f)/(u log u) lies between −κλ₁(f) and −κλ_{1/2}(f). Here κλ_μ counts kinked units, plus one for a non-zero always-on linear part, in the cheapest network computing f with margin μ. For m = 2:
- constant: κλ = 0;
- AND: κλ = 1 (one kinked unit or one linear part; it is linearly separable);
- XOR: κλ = 2 (a single kinked unit is monotone along a·x, so XOR needs two kinked units or a kink plus a linear part).

These values are the same at margins 1 and 1/2, so Theorem 8 predicts slopes of the log-probability increments of 0, −1 and −2.

## Setup

- **Networks.** [2,1] ReLU, g(x, y) = Σ_i v_i max(0, a_i·x + b_i·y − t_i) + c₀. f is computed with margin 1 if g ≥ 1 where f = 1 and g ≤ −1 where f = 0, for every y.
- **Prior.** a_i ∈ [−1,1]², b_i ∈ [−1,1]^u, t_i ∈ [−(2+u), 2+u], v_i ∈ [−8, 8], c₀ ∈ [−16, 16], all uniform.
- **Estimator** (`experiments/c/spike305_relu.c`), all components unbiased:
  - c₀ is integrated out exactly: valid c₀ form an interval; weight by its length/32 and sample c₀ inside it.
  - Thresholds are drawn from ½·U[−T, T] + ½·U[−3, 3] with exact weights.
  - Russian roulette on relevant draws: π = min(1, (ρ/Q)^u), where ρ is the product, over units not off at y = 0, of min(1, slack/|v_i|), and Q is the 99th percentile of ρ from a 2,000-pass pilot.
  - K = 8 inert draws per processed draw, from adaptive mixtures (uniform cube plus ℓ₁-balls of radius c·slack/|v_i|, c ∈ {0.7, 1, 1.4, 2}) with exact Irwin–Hall weights.
  - Validity is checked on all 4·2^u (x, y) by Gray-code enumeration.
- **Range.** u = 8…16 (u = 8 is needed for D(9)) for the three tasks, two independent seeds per cell (A: 305000 + 100·task + u, B: 306000 + 100·task + u). 50,000 passing relevant draws per cell for AND and XOR, 10,000 for the constant task.
- **Development disclosure (seed 7 only, not counted).**
  - An earlier prior (v ∈ [−2, 2], c₀ ∈ [−4, 4]) made margin-1 XOR realisable only at a corner of the box, with zero passes in 2·10⁹ draws. The box was widened to V = 8.
  - Pass rates were raised by c₀ integration and the threshold mixture; the pilot was reduced to 2,000.
  - Seed-7 test values: XOR ln P ≈ −69.2 (u = 9) and −117.9 (u = 16); AND ≈ −54.3 (u = 16); constant ≈ −0.92 (u = 16). Each had relative s.e. ≥ 0.8 for XOR and AND at 3,000 passes.
- **Script.** `python -m experiments.spike305 run [WORKERS]` → `experiments/results/spike305_raw/`; `python -m experiments.spike305 analyse` → `experiments/results/spike305.json`. Seeds are combined by inverse-variance weighting, and the slope s.e. is propagated as in Spike 301.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H305.0 | Reproducibility | seeds agree within 3 combined s.e. in ≥ 90% of cells | ≤ 70% |
| H305.1 | Theorem 8's rates | slope of D(u) on ln u over u = 9…16 within 0.5 of −1 (AND), within 0.6 of −2 (XOR), within 0.4 of 0 (constant) | AND or XOR off by ≥ 1.0 |
| H305.2 | XOR falls faster than AND | σ_XOR − σ_AND ≤ −0.5 | ≥ 0 |

Between the bounds is NEITHER. The slope s.e. is reported; if it exceeds 0.5 for a task, its part of H305.1 is flagged as underpowered.

## Results

`python -m experiments.spike305 run 4` (54 cells), then `analyse` → `experiments/results/spike305.json`.

| task (κλ) | D(u) = ln P_u − ln P_{u−1}, u = 9…16 | slope on ln u (± s.e.) | prediction |
|---|---|---|---|
| constant (0) | 0.08, −0.06, −0.03, −0.03, 0.04, 0.01, 0.06, −0.03 | **−0.003 ± 0.051** | 0 |
| AND (1) | −3.34, −3.15, −2.91, −3.28, −3.60, −2.86, −3.69, −2.54 | **+0.36 ± 0.49** | −1 |
| XOR (2) | −4.41, −7.86, −7.96, −7.26, −4.13, −7.95, −9.29, −6.71 | −3.05 ± 0.66 (underpowered) | −2 |

| ID | Verdict | Measured |
|---|---|---|
| H305.0 | **HELD** | seeds agree in 26/27 cells (96%) |
| H305.1 | **BROKEN** | AND off by 1.36 (≥ 1.0); XOR off by 1.05 (underpowered, s.e. 0.66); constant within 0.003 |
| H305.2 | **HELD** | σ_XOR − σ_AND = −3.41 |

**What it means.**
- The ReLU law's rate is *not* seen at u ≤ 16. AND's increments are flat at about −3.2 per inert input instead of falling like −ln u. XOR falls faster than AND, as predicted, but its slope is too noisy to pin down. The constant task is flat, as predicted.
- *Why (post-hoc diagnosis).* In Theorem 8 each needed unit's inert vector must lie in an ℓ₁-ball of radius r ≈ (output slack)/|v|. To make margin-1 XOR realisable at all, the prior had to allow |v| ≤ 8 and |c₀| ≤ 16 (the narrower boxes tried during development gave zero XOR passes). With these, r reaches about 15 for AND (slack up to ~15, |v| ≥ 1). The ball then barely constrains b ∈ [−1, 1]^u until u ≫ 15, and an unconstrained cube gives constant increments. In the threshold tests (Spikes 300–301) the radius is ≲ 2, which is why the −ln u rate appeared by u ≈ 9.
- So H305.1 is refuted as stated: the rate is not visible at u ≤ 16 under this prior. Theorem 8 is an asymptotic statement and is not contradicted, but it is *not numerically confirmed*. Reaching u ≫ 15 is out of range for exhaustive inert checking (2^u patterns).
- Lesson for any repeat: choose the prior so that slack/|v| stays small (for example, a task set that excludes XOR with V ≈ 2), or replace exhaustive y-checking with a worst-case search that scales to u ≈ 50.

