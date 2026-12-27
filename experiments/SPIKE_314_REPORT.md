# Spike 314: is the per-neuron inert headroom a polynomial of degree W − 1 in u? (leap L2, crossover law)

**Date:** 2026-12-27 · **Status:** answered (HELD ×4) · **Follows:** Spike 312 (H312.1 HELD, H312.2 HELD).

## Question

Spike 312's XOR counts are perfect squares, one factor per needed neuron, at every resolution measured:
- W = 1: √N_u = 4 (degree 0 in u);
- W = 2: √N_u = 20 + 8u (degree 1);
- W = 3: √N_u = 56, 104, 168, 248 at u = 0…3, which fits 8(u² + 5u + 7) (degree 2).

**Conjecture (found after seeing u ≤ 3, so tested here on new cells).** For XOR in [2,1] networks with weights in [−W, W], N_u = Q_W(u)² with Q_W an integer polynomial of degree exactly W − 1. The inert headroom of a needed unit is a polynomial whose degree equals the weight budget. In the continuum limit this becomes the factorial (ℓ1-ball-volume) law of Theorem 7, which is how L2's polynomial and factorial classes connect.

## Setup

- **Counter.** The frozen `experiments/c/spike291_thresh.c`, m = 2.
- **Cells.** W = 3, u = 4 (Spike 312's driver may already have started this cell; its file had not been written or read when this report was committed). W = 4, u = 0…4.
- **Counter change before any counted cell (method fix, recorded).** The frozen counter enumerates all pairs of distinct hidden truth tables (D² work, D ≈ 10⁵–10⁶ at n = 6). Its W = 3, u = 4 cell had run for over 30 minutes without finishing. It is replaced for this spike by `experiments/c/spike314_xor.c`. That counter counts the same network family but only for f = XOR, using the fact that an XOR network's output gate must be an AND or OR of literals of both hidden units, which reduces the work to small filtered sets. Before any counted cell, it reproduced all 13 known XOR counts exactly (W = 1, 2, 3 at u = 0…3; W = 2 at u = 4 = 2,704). The frozen counter's W = 3, u = 4 run (started by Spike 312's driver) is left running as an independent check where it finishes.
- **Script.** `python -m experiments.spike314 run` / `analyse` → `experiments/results/spike314.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H314.1 | Out-of-sample point at W = 3 | N₄(W = 3) = 8²·(16 + 20 + 7)² = 118,336 exactly | any other value |
| H314.2 | Square structure at W = 4 | N_u(W = 4) is a perfect square for all u = 0…4 | not a square for some u |
| H314.3 | Degree W − 1 = 3 at W = 4 | the 4th finite difference of √N_u over u = 0…4 is 0 and the 3rd is non-zero | the 4th difference is non-zero, or the 3rd is 0 |
| H314.4 | Exact formula (added before any W = 4 cell was run) | N_u(W = 4) = 14,400; 78,400; 304,704; 937,024; 2,433,600 at u = 0…4 | any cell differs |


**H314.4's formula.** Q_W(u) = 4 Σ_{a₁,a₂=1..W} Σ_{p+n = min(a₁,a₂)−1} C_{p,n}(u), with C_{p,n}(u) = Σ_{i,j} C(u,i) C(u−i,j) C(p,i) C(n,j), and N_u = Q_W(u)². Mechanism: a needed AND-type unit with relevant weights (a₁, −a₂) has min(a₁, a₂) valid thresholds. A threshold leaves slack p above and n below, with p + n = min(a₁, a₂) − 1. Its inert weights must have positive part summing to ≤ p and negative part summing to ≤ n, and C_{p,n}(u) counts such integer vectors. This reproduces every XOR count at W ≤ 3 and at W = 2, u = 4. It gives deg_u Q_W = W − 1 (from a₁ = a₂ = W), and it predicts N₄(W = 3) = 344² = 118,336 (H314.1).

If H314.2 is broken, H314.3 is evaluated on √N_u as a real number and reported as NEITHER unless the 4th difference is within 1% of the typical term.

## Results

Run 2026-12-27 (`experiments/results/spike314.json`; the counter takes about 3 s for all six cells).

| cell | predicted | counted |
|---|---|---|
| W = 3, u = 4 | 118,336 | 118,336 |
| W = 4, u = 0 | 14,400 | 14,400 |
| W = 4, u = 1 | 78,400 | 78,400 |
| W = 4, u = 2 | 304,704 | 304,704 |
| W = 4, u = 3 | 937,024 | 937,024 |
| W = 4, u = 4 | 2,433,600 | 2,433,600 |

| ID | Verdict | Measured |
|---|---|---|
| H314.1 | **HELD** | N₄(W = 3) = 118,336 |
| H314.2 | **HELD** | all W = 4 counts are squares: √N = 120, 280, 552, 968, 1,560 |
| H314.3 | **HELD** | 3rd differences 32, 32; 4th difference 0 (degree exactly 3) |
| H314.4 | **HELD** | all five W = 4 counts equal the closed formula exactly |

**Reading.** The XOR count on a weight grid is an exact square of a slack-budget sum (Theorem 11 in `research/NETWORK_CODIMENSION.md`). For needed units, the grid razor is *polynomial* in u, of degree W − 1 per unit (the weight budget). As W → ∞ with rescaled weights, the top terms become the ℓ₁-ball volumes, which give Theorem 7's factorial law. That is the precision crossover of leap L2, now exact.
