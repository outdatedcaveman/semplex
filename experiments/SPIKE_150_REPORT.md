# Spike 150: Pre-registered replication of "wide nets carry the code bit in a subspace, not a unit" (P150), with an untrained-feature null

**Date:** 2026-12-05 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 42 (Gemini, not pre-registered; P150: on one factored n = 8 task, the strongest single-unit correlation with the code bit falls from width 8 to 32, 0.371 → 0.306, while a linear-subspace probe rises to R² = 0.985). **Gap:** D1. This is the last used Gemini result.

## Why this test

P150 rests on one task and 5 seeds per width, and it has no chance level for the probe. A linear probe of a 4-bit parity from 32 random tanh features could already be high. This spike replicates the measurement with 20 fresh seeds per width and adds an untrained-net null.

## Design

- **Task (unchanged).** n = 8, f(x) = (x₀⊕x₁⊕x₂⊕x₃) ∧ ((x₄∨x₅) ⊕ (x₆∧x₇)). The code bit is c = x₀⊕x₁⊕x₂⊕x₃. All 256 inputs, encoded ±1.
- **Nets (as Spike 42, reimplemented in numpy).**
  - tanh MLP, widths W ∈ {4, 8, 16, 32}.
  - W₁ ~ N(0, 1/8), b₁ = 0, W₂ ~ N(0, 1/W), b₂ = 0.
  - Mean logistic loss plus 1e-4(‖W₁‖² + ‖W₂‖²).
  - Adam lr 0.03, β = (0.9, 0.999), ε = 1e-8, 800 full-batch steps.
  - 20 seeds per width, seed 15,000 + W.
- **Measures, per width (means over seeds):**
  - accuracy;
  - `unit`: max over units of |corr(h_j, c)|;
  - `R²`: least-squares linear probe of c from [H, 1] on all 256 inputs.
  - Null: the same probe on the *untrained* net's hidden layer at initialisation (`R²_init`).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H150.1 | Single-unit alignment falls with width once accuracy saturates | `unit`(32) ≤ `unit`(8) − 0.03 | `unit`(32) ≥ `unit`(8) |
| H150.2 | The code bit is recovered in a subspace at width 32 | `R²`(32) ≥ 0.90 and ≥ `R²`(8) + 0.15 | `R²`(32) ≤ `R²`(8) |
| H150.3 | The subspace code is learned, not present at initialisation | `R²`(32) − `R²_init`(32) ≥ 0.20 | ≤ 0.05 |

Anything else is *neither*.

**Pre-stated reading.**
- **All held:** P150 moves from exploratory to supported with a chance level. D1's last used Gemini result is then replicated, and D1 closes.
- **H150.3 broken:** the subspace R² is mostly what random tanh features give. P150 then says nothing about learning and is marked uninformative.

## Commands

```
python -m experiments.spike150 run
python -m experiments.spike150 analyse
```

## Results

(to be filled after the run)
