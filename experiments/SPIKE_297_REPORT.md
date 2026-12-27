# Spike 297: does the probability of a task fall like (u!)^(−w*) under a uniform weight prior? (numerical test of Theorem 7)

**Date:** 2026-12-27 · **Status:** pre-registered (no run yet) · **Follows:** Theorem 7 (P475), Spikes 290–292, 295.

## Question

Theorem 7 (paper proof) says that for real-weight [w,1] threshold networks with parameters drawn uniformly from a box,

  ln P_u(f) = −w*(f) · u ln u + O(u).

Here P_u(f) is the probability that the network computes f for every inert input. Neurons the task does not need cost nothing; each needed neuron's inert weights must lie in an ℓ₁-ball of bounded radius. The theorem has not been checked numerically. Its two-sided structure (rate, and which neurons keep bounded inert mass) can be checked by Monte Carlo at small u.

## Setup

- **Model.** [2,1] networks, m = 2 relevant inputs, u inert inputs. All parameters are independent uniform:
  - hidden a_i ∈ [−1,1]², b_i ∈ [−1,1]^u, t_i ∈ [−(2 + u), 2 + u];
  - output v ∈ [−1,1]², t₀ ∈ [−2, 2].
  - h_i = [a_i·x + b_i·y ≥ t_i], o = [v·h ≥ t₀].
- **Tasks.** f ≡ 1 (w* = 0), f = x₁ ∧ x₂ (w* = 1), f = x₁ ⊕ x₂ (w* = 2).
- **Estimator.** Direct Monte Carlo in C (`experiments/c/spike297_mc.c`, xorshift128+ RNG). Each sample is checked on the 4 rows with y = 0 first and stops at the first wrong row. Four processes with distinct seeds; counts are summed.
- **Range.** Per (task, u), sampling stops at 4,000 hits or a cap of 2·10¹⁰ samples. u = 0…6 for the constant and AND tasks; u = 0…5 for XOR.
- **Recorded.** For every hit, ‖b₁‖₁ and ‖b₂‖₁. Their mean minimum and mean maximum are kept per cell.
- **Statistic.** D(u) = ln P_u − ln P_{u−1}. Theorem 7 gives D(u) = −w* ln u + c(u) with c bounded. The slope σ(f) is the least-squares slope of D(u) on ln u over u = 2…U, where U is the largest u with ≥ 200 hits.
- **Script.** `python -m experiments.spike297 run` (compiles and runs the C code) → `experiments/results/spike297_raw/`; `python -m experiments.spike297 analyse` → `experiments/results/spike297.json`.

**Amendments before any counted run** (recorded 2026-12-27; only a 10⁷-sample timing test at u ≤ 2 had been run):
1. *Estimator.* Relevant parameters (a, t, v, t₀) are drawn and checked on the y = 0 rows. Each draw that passes gets K = 64 independent inert-weight draws (b₁, b₂), checked on the remaining rows. P_u is estimated as Σ(hits/K)/N over N relevant draws. This is unbiased, and much more efficient for rare inert events. The sample cap 2·10¹⁰ counts relevant draws N; the hit target 4,000 counts raw (b-level) hits.
2. *Parallelism.* Each (task, u) cell is one process with its own seed (297000 + 100·task + u), and cells run in parallel. This replaces four processes per cell.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H297.1 | Rate: D(u) falls like −w* ln u | \|σ(f) + w*(f)\| ≤ 0.6 for all three tasks | \|σ(f) + w*(f)\| ≥ 1.2 for some task |
| H297.2 | Both XOR neurons keep bounded inert mass | mean max_i ‖b_i‖₁ over XOR hits: value at U divided by value at u = 2 ≤ 1.8 | ≥ 2.3 (linear growth would give U/2) |
| H297.3 | For AND, one neuron is free: its inert mass grows like a uniform vector's (mean u/2) | mean max_i ‖b_i‖₁ over AND hits: value at u = 6 divided by value at u = 2 ≥ 2.2 | ≤ 1.6 |

Between the bounds is NEITHER. The 0.6 tolerance in H297.1 allows for the O(1/u) corrections expected at u ≤ 6: margin-radius tilting, and the 1/(2 + u) threshold factor.

**What a verdict means.**
- **All held:** the continuous-weight law and its mechanism are visible at u ≤ 6. The probability of a task falls super-exponentially, in proportion to its minimal width, and the needed neurons are the ones with bounded inert mass.
- **H297.1 broken:** Theorem 7's rate is wrong, or does not show up at small u.

## Results

(none yet)
