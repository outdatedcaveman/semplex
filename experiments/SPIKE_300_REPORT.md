# Spike 300: Theorem 7's rate at large u, by importance sampling (follows Spike 297)

**Date:** 2026-12-27 · **Status:** pre-registered (no run yet) · **Follows:** Spike 297 (P480), Theorem 7 (P475).

## Question

Spike 297 confirmed Theorem 7's mechanism but could not reach its asymptotic regime: XOR became unreachable beyond u = 3, and the 1/u corrections dominated at u ≤ 6. Theorem 7 predicts D(u) = ln P_u − ln P_{u−1} = −w* ln u + c + o(1). The post-hoc AND fit in Spike 297 suggests a correction of about −γ/u with γ ≈ 1.4. At u ≥ 9 that correction changes the slope by roughly γ/u ≈ 0.1–0.2, so the rate should be visible there.

## Setup

- **Model and tasks.** Exactly as Spike 297: [2,1] real-weight threshold networks, m = 2, uniform box prior; tasks constant (w* = 0), AND (w* = 1), XOR (w* = 2).
- **Estimator (importance sampling).**
  - Relevant parameters (a, t, v, t₀) are drawn from the prior and checked on the y = 0 rows, as in Spike 297.
  - Each passing draw gets K = 64 inert draws. Each neuron's b_i is drawn independently from the mixture q = ½·Uniform([−1,1]^u) + ½·Uniform({‖b‖₁ ≤ 2} ∩ [−1,1]^u).
  - The second component's volume is exact: 2^u·F_u(2), with F_u(2) = (2^u − u)/u! (Irwin–Hall). It is sampled by drawing from the simplex {x ≥ 0, Σx ≤ 2} by exponential spacings, rejecting if any x_k > 1, then attaching random signs.
  - Each draw carries the weight Π_i p(b_i)/q(b_i), with p uniform on the cube. The estimator is unbiased because q covers the whole cube.
  - Validity is checked on all 4·2^u rows. Early exit, with the four extreme y's for (b₁, b₂) checked first.
- **Range.** u = 1…16 for all three tasks. Per cell, stop after 100,000 passing relevant draws or 2·10⁹ relevant draws (third and fourth amendments below).
- **Code.** `experiments/c/spike300_is.c`; `python -m experiments.spike300 run [WORKERS]` → `experiments/results/spike300_raw/`; `python -m experiments.spike300 analyse` → `experiments/results/spike300.json`.

**Amendment before any counted run** (2026-12-27; only timing tests with seed 7 at u ≤ 10 had been run).
- A single radius-2 ball is far wider than the valid inert region (ℓ₁ ≈ 0.3–0.5), giving about one hit per 10⁶ inert draws at u = 10 for AND.
- The proposal is now a mixture: 0.25·Uniform(cube) + 0.15 each of Uniform({‖b‖₁ ≤ R} ∩ cube) for R = 2, 1, ½, ¼, ⅛.
- Volumes are exact: (2R)^u/u! for R ≤ 1, and 2^u·F_u(2) for R = 2. The weight is p/q summed over all components containing b. It remains unbiased.
- The pre-run tests agreed with Spike 297 at u = 2 (AND 1.0·10⁻⁴ vs 1.17·10⁻⁴; XOR 8.8·10⁻⁸ vs 8.9·10⁻⁸).

**Second and third amendments before any counted run** (2026-12-27; still only seed-7 timing tests).
- *Adaptive proposal.* Fixed radii gave effective sample sizes near 1 at u ≥ 10, because valid inert mass sits just inside each neuron's margin m_i = min_x |a_i·x − t_i| (volume ∝ r^u).
  - Each neuron's proposal is now 0.2·Uniform(cube) + 0.2 each of Uniform({‖b‖₁ ≤ c·m_i} ∩ cube) for c = 0.7, 1, 1.4, 2, with radius capped at 3.
  - Volumes come from the Irwin–Hall CDF F_u(R) = (1/u!)·Σ_{k ≤ R} (−1)^k C(u,k)(R − k)^u.
  - The proposal depends only on the already-drawn relevant parameters, so the estimator stays unbiased.
- *Stopping rule.* Each cell stops after 20,000 passing relevant draws (cap 2·10⁹ draws), with K = 8 inert draws each, replacing the 2,000-hit rule. Variance across relevant draws dominated: a hit target was met after about 15 relevant draws.
- *Uncertainty.* The standard error of P_u is computed across relevant draws. The analysis uses it to report the uncertainty of D(u) and σ.

**Fourth amendment before any counted run** (2026-12-27; still only seed-7 timing tests).
- *Stopping rule.* 100,000 passing relevant draws per cell, replacing 20,000.
- *XOR thresholds.* A network passing the y = 0 XOR check must have both neurons non-constant at y = 0, i.e. t_i ∈ (−2, 2]. A constant neuron leaves a single-neuron function, which cannot be XOR.
  - For XOR, t_i is therefore drawn from U[−2, 2] and each draw is reweighted by (4/(2T))², T = 2 + u. This is exact.
  - The constant and AND tasks keep the full prior range, since a constant neuron can be part of an AND network.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H300.0 | Estimator check: importance sampling agrees with Spike 297's direct Monte Carlo | \|Δ ln P_u\| ≤ 0.15 for every cell Spike 297 measured with ≥ 2,000 hits (AND u ≤ 6, XOR u ≤ 3, constant u ≤ 6) | any \|Δ\| ≥ 0.4 |
| H300.1 | Theorem 7's rate at large u | slope σ of D(u) on ln u over u = 9…16 satisfies \|σ + w*\| ≤ 0.4 for AND and for XOR, and \|σ\| ≤ 0.4 for the constant task | \|σ + w*\| ≥ 0.9 for AND or XOR |
| H300.2 | Mechanism at large u | at u = 16: mean max ‖b‖₁ over XOR hits ≤ 2.5, and over AND hits ≥ 6 (a free uniform vector has mean 8) | XOR ≥ 5, or AND ≤ 3 |

Between the bounds is NEITHER. Hit means are importance-weighted.

**What a verdict means.**
- **H300.1 held:** Theorem 7's super-exponential rate −w*·u ln u is visible numerically once u is large enough. The probability of a task under a uniform weight prior falls like (u!)^{−w*}.
- **H300.1 broken with H300.0 held:** the rate is not what Theorem 7 says, and the proof needs re-examination.

## Results

(none yet)
