# Spike 307: the ReLU law with a small-slack prior (follows Spike 305)

**Date:** 2026-12-27 · **Status:** pre-registered (no run yet) · **Follows:** Spike 305 (P487), Theorem 8 (P485).

## Question

Spike 305 could not see Theorem 8's rate at u ≤ 16. The post-hoc diagnosis concerns the radius of the ℓ₁-ball that holds a needed unit's inert weights, r = Γ/|v| (Γ is the output slack). Margin 1 bounds it by r ≤ ((Σ_i |v_i|·‖a_i‖₁)/2 − 1)/|v|. With output weights |v| ≤ 8 that allows r ≈ 15, so the 1/u! regime starts only at u ≫ 15. With |v| ≤ 2 (and |c₀| ≤ 4) the same bound gives r ≤ 3. Theorem 8's rate should then be visible at u = 9…16.

XOR is not robustly realisable with margin 1 at V = 2 (only at a corner of the box), so this spike uses AND (κλ = 1) and the constant task (κλ = 0).

## Setup

- **Estimator.** Spike 305's (frozen `experiments/c/spike305_relu.c`), copied to `experiments/c/spike307_relu.c` with only the prior changed: v_i ∈ [−2, 2], c₀ ∈ [−4, 4] (integrated out, weight length/8). Everything else is as in Spike 305: m = 2, a_i ∈ [−1,1]², b_i ∈ [−1,1]^u, t_i ∈ [−(2+u), 2+u] with the same threshold mixture, roulette, adaptive inert proposals, and exhaustive Gray-code validity check.
- **Range.** u = 8…16; two seeds per cell (A: 307000 + 100·task + u, B: 308000 + 100·task + u); 50,000 passing relevant draws per cell for AND, 10,000 for the constant task.
- **Script.** `python -m experiments.spike307 run [WORKERS]` → `experiments/results/spike307_raw/`; `python -m experiments.spike307 analyse` → `experiments/results/spike307.json`. Analysis as in Spike 305.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H307.0 | Reproducibility | seeds agree within 3 combined s.e. in ≥ 90% of cells | ≤ 70% |
| H307.1 | Theorem 8's rate for a one-unit ReLU task | slope of D(u) on ln u over u = 9…16 within 0.5 of −1 for AND, and within 0.4 of 0 for the constant task | AND off by ≥ 1.0 |

Between the bounds is NEITHER. If the AND slope s.e. exceeds 0.5, H307.1 is flagged as underpowered.

**What a verdict means.**
- H307.1 held: once the prior keeps the needed unit's ℓ₁ radius small, Theorem 8's (u!)^{−κλ} rate appears, as in the threshold case. That confirms Spike 305's diagnosis prospectively.
- H307.1 broken: the diagnosis is wrong, or the ReLU law itself fails.

## Results

(none yet)
