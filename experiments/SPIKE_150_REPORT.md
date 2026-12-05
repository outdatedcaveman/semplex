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

`experiments/results/spike150.json`; raw outputs in `spike150_raw/rows.json`. 20 seeds per width.

| width | accuracy | max single-unit \|corr\| | probe R² | probe R² at init |
|---|---|---|---|---|
| 4 | 0.786 | 0.128 | 0.166 | 0.000 |
| 8 | 0.958 | 0.317 | 0.573 | 0.000 |
| 16 | 1.000 | 0.336 | 0.902 | 0.000 |
| 32 | 1.000 | 0.312 | **0.981** | 0.000 |

Spike 42 had: unit 0.371 / 0.346 / 0.306 and R² 0.691 / 0.903 / 0.985 at widths 8 / 16 / 32.

### Verdicts

- **H150.1 NEITHER.** Single-unit alignment barely falls from width 8 to 32 (0.317 → 0.312, −0.005; bar −0.03). It peaks at width 16. The "steady degradation" of P150 does not replicate.
- **H150.2 HELD.** The subspace probe reaches R² = 0.981 at width 32, up 0.408 from width 8 (bar ≥ 0.90 and +0.15).
- **H150.3 HELD.** The untrained hidden layer gives R² = 0.000 at every width (bar: learned − init ≥ 0.20).

### What this means

- **The subspace half of P150 replicates.** Wide nets carry the code bit c = x₀⊕x₁⊕x₂⊕x₃ almost perfectly in a linear subspace of the hidden layer, and the subspace code grows with width.
- **The single-unit half does not.** No single unit ever carries the code bit well (|corr| ≈ 0.31–0.34 from width 8 up), but it does not get *worse* with width either. The bifurcation story ("monosemanticity degrades as the subspace rises") is replaced by: single units stay weak, the subspace becomes strong.
- **Caveat on the null.** The init R² is exactly zero by symmetry, not by chance. Biases start at 0 and tanh is odd, so every initial hidden unit is an odd function of x, while the 4-bit parity code is even. The null therefore shows that training must break this symmetry (move the biases) before the code can appear at all. It is a structural baseline, not a chance level for the probe.
- With this, all three used Gemini results are dealt with:
  - P131 replicated (P271);
  - P132 replicated (P265);
  - P150 replicated in its subspace part, with the single-unit decline dropped from use.
