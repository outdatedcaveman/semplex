# Spike 162: Depth at n = 5 beyond symmetric functions: XORs of two threshold units

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** P278 (no depth advantage at n = 4) and Spike 157 (P284: none for symmetric functions at n = 5). **Gap:** A7.

## Why this test

An XOR of two halfspaces, g = [u₁ ≠ u₂], has an obvious depth-3 circuit: two first-layer units, then XOR. Depth 2 may need more hidden units when the two hyperplanes are not parallel. This is the most natural non-symmetric family where depth could help at n = 5.

## Design

- **Functions.** 20 functions g(x) = [w₁·x + b₁ ≥ 0] ⊕ [w₂·x + b₂ ≥ 0] on {0,1}⁵.
  - Weights are integers in [−3, 3] and biases integers in [−6, 6], drawn with seed 16,200.
  - A function is kept only if it is not constant, not a single threshold function (checked by depth-2 width 1 `sat`), and distinct from earlier ones up to complement.
- **Search.** Spike 157's procedure, unchanged:
  - depth-2 cost is the smallest hidden width 1–6 that is `sat`, with all smaller widths `unsat`;
  - depth-3 architectures (w₁, w₂) with w₁ + w₂ below that width;
  - `netsolve` with W = 4 and a 20-second limit.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H162.1 | Depth lowers threshold-circuit cost for some XOR-of-halfspaces at n = 5 | ≥ 1 depth-advantaged function | none, and every function decided |

Anything else (unknowns blocking a decision) is *neither*.

## Commands

```
python -m experiments.spike162 run
python -m experiments.spike162 analyse
```

## Results

(to be filled after the run)
