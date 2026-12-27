# Spike 304: Theorem 10 at a size never counted (∧/⊕, m = 2, s = 8; theory-first)

**Date:** 2026-12-27 · **Status:** pre-registered (no run yet) · **Follows:** Theorem 10 (P482), Spike 299 (P478).

## Question

Theorem 10 (paper proof) gives the exact u-degree of ∧/⊕ program counts:

  deg_u N_s(f) = max over k with s ≥ L_k + 2k of [k + max(0, s − L_k − 2k − 1)].

It agreed with all 1,108 existing exhaustive cases (s ≤ 7). The proof is not machine-checked. A cheap independent test is a size that has never been counted: s = 8 at m = 2. The theorem fixes every degree there before the count is run.

## Setup

- **Counter.** `experiments/c/spike304_xor2.c`: the frozen `spike288_xor3.c` with M = 2. Same enumeration: plane binary trees, ∧/⊕ gates, literal leaves over x₁, x₂ and canonical fresh variables (first occurrence positive). Sharded over 4 processes at s = 8.
- **Degree.** The largest number of fresh variables with a non-zero count. All coefficients are counts, hence non-negative, so this is deg_u N_s(f).
- **Prediction.** L_k from Spike 299's frozen dynamic programme (`experiments/spike299.py:lk_table`, k ≤ 4), inserted into Theorem 10's formula.
- **Script.** `python -m experiments.spike304 run` → `experiments/results/spike304_raw/`; `python -m experiments.spike304 analyse` → `experiments/results/spike304.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H304.0 | The counter is correct: for s ≤ 7 its counts equal Spike 286's frozen m = 2 counts exactly | all (s, f, number of fresh variables) counts equal | any difference |
| H304.1 | Theorem 10 at s = 8 | the measured degree equals the theorem's value for all 14 non-constant f | any mismatch |

**What a verdict means.**
- H304.1 broken (with H304.0 held): Theorem 10's proof has an error.
- H304.1 held: the exact law extends to a size outside all data used so far.

## Results

(none yet)
