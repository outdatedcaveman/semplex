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
- **Range.** u = 1…16 for all three tasks. Per cell, stop at 2,000 hits or 2·10⁹ relevant draws.
- **Code.** `experiments/c/spike300_is.c`; `python -m experiments.spike300 run [WORKERS]` → `experiments/results/spike300_raw/`; `python -m experiments.spike300 analyse` → `experiments/results/spike300.json`.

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
