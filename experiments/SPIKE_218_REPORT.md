# Spike 218: Does the path-norm selection law predict n = 6 completions prospectively, with β fixed at n = 4?

**Date:** 2026-12-10 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 217 (P346: at n = 4 the law is P(f) ∝ exp(−β·PN(f)), with the exact ℓ₁ path norm PN). **Gaps:** U1, E3.

## Why this test

Exact circuit costs stop at n = 4, but the path norm needs only an LP, so the law can be tested where the atlas cannot reach. The decisive version is prospective: the sharpness β is frozen from n = 4 and used unchanged at n = 6.

**Frozen parameters**, fitted on all 200 n = 4 tasks and 2,000 nets of Spike 139 before this commit:
- β_PN = 3.2557 for the model exp(−β·PN);
- κ = 0.8568 for the kernel-only model exp(−κ·K).

## Design

- **Tasks.** The first 100 targets of `spike36.tasks(6)`: two-layer threshold functions, balanced between 25% and 75%, not linearly separable. For each, 58 of 64 inputs are seen (numpy seed 21_800 + task index), so each task has 2⁶ = 64 candidate completions.
- **Nets.** `spike36.train(6, tasks, "tanh", 10 seeds, width 8, lr 0.03, out 0.5, seed 21_810)`, the same recipe as Spike 139. Only fitted nets are used.
- **PN.** Spike 155's LP and tanh dictionary ported to 7 input coordinates ([x; 1] with x ∈ {−1, 1}⁶): scales {1, 2, 4, 8}, 2,000 directions per scale, seed 15_500. Each candidate completion is fitted on all 64 inputs at margin 1.
- **Kernel.** The erf NNGP kernel plus a linear term, as in Spike 210, at n = 6.
- **Prospective scoring.** Log-likelihood per net run of: uniform; the frozen kernel law; the frozen PN law.
- **Refit check.** β_PN is also refitted at n = 6 on all tasks.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H218.1 | The frozen PN law beats the frozen kernel law prospectively | ll(PN) − ll(kernel) ≥ +0.20 nats/run | ≤ 0 |
| H218.2 | The frozen PN law beats uniform | ll(PN) − ll(uniform) ≥ +0.50 | ≤ 0 |
| H218.3 | β is universal across n | the refitted β at n = 6 is within 30% of 3.2557 | it differs by more than 60% |

Anything between the two bounds is NEITHER.

## Commands

```
python -m experiments.spike218 nets
python -m experiments.spike218 pn K/N     (4 shards)
python -m experiments.spike218 analyse
```
