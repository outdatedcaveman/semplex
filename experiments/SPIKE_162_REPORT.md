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

`experiments/results/spike162.json`; raw solver statuses in `spike162_raw/results.json`. 20 functions, all decided.

- Depth-2 cost: 2 hidden units for 16 functions, 3 for 4.
- For every function, every cheaper depth-3 architecture is `unsat`.

### Verdicts

- **H162.1 BROKEN.** No XOR of two halfspaces at n = 5 is cheaper at depth 3.

### What this means

- XOR of two halfspaces, the family with the most obvious depth-3 circuit, is computed by depth-2 circuits with only 2–3 hidden units at n = 5. Depth never wins.
- With P278 (all of n = 4) and P284 (all symmetric functions at n = 5), threshold circuits at these sizes show no depth advantage in neuron count. Gap A7's "targets that need depth" does not exist in the atlas's reach. It requires n well above 5 or a different cost measure (e.g. weight size). This is a finding about the atlas, and it closes the depth question at small n.
