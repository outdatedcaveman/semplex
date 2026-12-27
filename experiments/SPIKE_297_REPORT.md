# Spike 297: does the probability of a task fall like (u!)^(−w*) under a uniform weight prior? (numerical test of Theorem 7)

**Date:** 2026-12-27 · **Status:** answered (pre-registered in d62ee8e, amended before any counted run in 40c5c89; verdicts below) · **Follows:** Theorem 7 (P475), Spikes 290–292, 295.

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

`python -m experiments.spike297 run 2`, then `analyse` → `experiments/results/spike297.json`; raw cells in `experiments/results/spike297_raw/`.

| task (w*) | ln P_u, u = 0, 1, 2, … | D(u) = ln P_u − ln P_{u−1} | slope σ of D on ln u (u = 2…U) | mean max ‖b‖₁ over hits |
|---|---|---|---|---|
| constant (0) | −0.72, −0.84, −0.69, −0.75, −0.78, −0.68, −0.82 | −0.12, +0.16, −0.06, −0.03, +0.10, −0.14 | −0.16 (U = 6) | 0.67 … 3.41 (free) |
| AND (1) | −5.32, −7.09, −9.05, −11.11, −13.25, −15.46, −17.81 | −1.77, −1.96, −2.06, −2.14, −2.21, −2.35 | **−0.33** (U = 6) | 0.53, 0.99, 1.49, 1.97, 2.47, 2.96 |
| XOR (2) | −8.86, −12.35, −16.24, −20.24 (u = 4: 34 hits, u = 5: 0 hits at the 2·10¹⁰ cap) | −3.50, −3.88, −4.01 | **−0.31** (U = 3) | 0.29, 0.44, 0.54 |

| ID | Verdict | Measured |
|---|---|---|
| H297.1 | **BROKEN** | σ + w* = −0.16 (constant), 0.67 (AND), **1.69 (XOR) ≥ 1.2** |
| H297.2 | **HELD** | XOR mean max ‖b‖₁ ratio, u = 3 over u = 2: 1.23 (≤ 1.8) |
| H297.3 | **HELD** | AND mean max ‖b‖₁ ratio, u = 6 over u = 2: 2.98 (≥ 2.2; a free uniform vector gives 3) |

**What it means.**
- *The mechanism is visible; the asymptotic rate is not.*
  - In networks computing XOR, both neurons keep bounded inert ℓ₁ mass (0.29 → 0.54 while u triples).
  - In networks computing AND, one neuron's inert mass grows exactly like a free uniform vector's (u/2), while the needed neuron's stays bounded (mean min ‖b‖₁ ≈ 0.6 at u = 6).
  - That is Theorem 7's structure.
- *The rate.* The pre-registered slope of D(u) on ln u is far from −w* at u ≤ 6 (XOR only reaches u = 3). This does not contradict Theorem 7, which is asymptotic. But the hypothesis that its rate shows up at u ≤ 6 is refuted. The per-step levels of D still order cleanly by w*: about 0, −2 and −4.
- *Exploratory, post hoc (not a verdict).* The AND increments are fitted by D(u) = −ln u + c − γ·ln(u/(u − 1)) with c = −0.33 and γ = 1.40; residuals are ≤ 0.064 over u = 2…6. The γ term is what a margin-radius distribution with density vanishing linearly at its maximum produces (E[r^u] ∝ r_max^u · u^{−γ}). A w* = 0 model cannot fit, since it would need γ < 0. But a plain linear trend predicts u = 7, 8 within Monte Carlo noise of this model too, so no follow-up at reachable u can separate them. Direct Monte Carlo cannot reach Theorem 7's asymptotic regime.
