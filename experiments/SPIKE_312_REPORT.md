# Spike 312: does finer weight precision extend the factorial regime? (leap L2, precision crossover)

**Date:** 2026-12-27 · **Status:** answered (H312.1 HELD, H312.2 HELD) · **Follows:** Spikes 290–291 (P465, P466), `research/LEAPS.md` (L2).

## Question

L2 predicts that a weight grid of resolution 1/W behaves like continuous weights (a factorial-type regime, where a needed unit's admissible inert vectors grow quickly with u) up to u* ∝ W, and polynomially after that. For XOR in [2,1] networks (both units needed), the count ratio r_W(u) = N_u/N_{u−1} measures how much inert headroom the needed units gain per irrelevant input:
- W = 1: r = 1 exactly (Theorem 3);
- W = 2: (20 + 8u)², so r = 1.96, 1.65, 1.49 at u = 1, 2, 3 (Spike 291).

L2 predicts more headroom at finer resolution, and a slow decline in u.

## Setup

- **Counter.** The frozen `experiments/c/spike291_thresh.c` (hidden weights in [−W, W], thresholds [−nW, nW+1], output v ∈ {−1, 0, 1}², t₀ ∈ [−2, 3]), run with m = 2, W = 3, u = 0…3. W = 1 and W = 2 values are from the frozen Spikes 290/291 raw counts.
- **f.** XOR (truth table 6).
- **Script.** `python -m experiments.spike312 run` / `analyse` → `experiments/results/spike312.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H312.1 | Finer grids give more inert headroom | at each u = 1, 2, 3: r_1(u) < r_2(u) < r_3(u) | r_3(u) ≤ r_2(u) for some u |
| H312.2 | Headroom per input declines with u (crossover) | at W = 3, r_3(1) > r_3(2) > r_3(3) | r_3 non-decreasing over u = 1…3 |

**What a verdict means.**
- Both held: weight precision sets how long a network stays in the continuous-like Occam regime, the crossover of L2.

## Results

Run 2026-12-27 (`experiments/results/spike312.json`).

| u | N(W=1) | N(W=2) | N(W=3) | r₁ | r₂ | r₃ |
|---|---|---|---|---|---|---|
| 0 | 16 | 400 | 3,136 | | | |
| 1 | 16 | 784 | 10,816 | 1 | 1.96 | 3.45 |
| 2 | 16 | 1,296 | 28,224 | 1 | 1.65 | 2.61 |
| 3 | 16 | 1,936 | 61,504 | 1 | 1.49 | 2.18 |

| ID | Verdict | Measured |
|---|---|---|
| H312.1 | **HELD** | r₁ < r₂ < r₃ at u = 1, 2, 3 |
| H312.2 | **HELD** | r₃ = 3.45 > 2.61 > 2.18 |

**Post-hoc observation, not a verdict.** Every count is a perfect square, one factor per needed neuron: √N = 4; 20 + 8u; 56, 104, 168, 248 = 8(u² + 5u + 7). The per-neuron headroom looks like a polynomial in u of degree W − 1. This was noticed after the data, so it is tested on new cells in Spike 314.
