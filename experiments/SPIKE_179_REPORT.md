# Spike 179: The consensus law at width 32 and on cost-4 targets at n = 8 (gap A6)

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 50 (P173, P174: at n = 8, width 8, cost-3 targets, the graded circuit consensus p̂ beats the kernel at predicting nets, and the share of circuits per value tracks the share of seeds, ρ ≈ 0.78). **Gap A6** (E3) closes when "the consensus law [is] re-measured at width ≥ 32 and on cost-4 targets at n = 8".

## Design

- **Part W (width).** Spike 50's cell `n8_s96` (n = 8, 96 of 256 inputs seen, cost-3 targets) with its 20-sample circuit consensus p̂ (frozen). New nets: tanh, width **32**, AdamW lr 0.03·√(8/32), out-scale 0.5·√(8/32), 3,000 steps, 10 seeds, seed 17,900.
- **Part C (cost 4).**
  - New targets at n = 8: random 3-hidden-unit threshold functions, weights in [−3, 3], biases in [−8, 8], output weights in [−2, 2], with 25–75% ones. Seed 17,950.
  - 96 seen inputs per task (seed 17,951).
  - A task is kept if `netsolve.compile_partial` (W = 4, 60 s) gives a partial cost of exactly **4**, until 40 tasks or 200 candidates.
  - Circuit consensus: 20 random-objective samples of minimum-cost circuits (Spike 50's procedure).
  - Nets: tanh at width 8 and width 32 (as above), 10 seeds, seeds 17,960 / 17,961.
- **Measures** (Spike 50's analysis, unchanged):
  - `agree_graded` and `agree_kernel` (nets vs graded consensus / NTK on held-out inputs);
  - ρ = Spearman(p̂, q) over mixed held-out inputs, where q is the share of seeds outputting 1;
  - guards: compiled ≥ 90% (of kept tasks), fit ≥ 0.9, mixed inputs ≥ 300 (Part C) or ≥ 500 (Part W).

## Hypotheses and kill criteria

Thresholds are those of H50.2 and H50.3.

| ID | Cell | Held if | Broken if |
|---|---|---|---|
| H179.1 | Part W, width 32, cost 3 | `agree_graded − agree_kernel` ≥ +0.03 **and** ρ ≥ 0.40 | `agree_graded − agree_kernel` ≤ 0 **or** ρ ≤ 0.10 |
| H179.2 | Part C, width 8, cost 4 | same | same |
| H179.3 | Part C, width 32, cost 4 | same | same |

Anything else is *neither*; a failed guard gives NO VERDICT. **A6 closes** if H179.1 and at least one of H179.2–3 hold.

## Commands

```
python -m experiments.spike179 tasks
python -m experiments.spike179 occam
python -m experiments.spike179 nets
python -m experiments.spike179 analyse
```

## Results

(to be filled after the run)
