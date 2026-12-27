# Spike 305: the ReLU codimension law (Theorem 8), by importance sampling

**Date:** 2026-12-27 · **Status:** pre-registered (no counted run yet) · **Follows:** Theorem 8 (P485), Spikes 300–301 (P481, P484).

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

(none yet)
