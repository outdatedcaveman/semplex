# Spike 214: Laziness moves the weight of the selection law from circuit cost to the kernel

**Date:** 2026-12-10 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 210 (P340): at n = 4, completions follow P ∝ exp(−β·cost − κ·kernel distance);
- Spikes 145 and 149 (P269, P276): under GD, the output scale α moves nets from rich to lazy.

**Theory:** `research/UNIFIED_THEORY.md`. The regime sets the learner's dictionary: rich nets price circuit cost, lazy nets price RKHS distance. **Gaps:** U1, E2.

## Why this test

If the law is right, laziness changes the *weights* (β, κ) of one law, not the law itself. The kernel term should take a larger share as α grows, and the two-term form should beat both single-term forms at every α.

## Design

- **Tasks.** Spike 139's 200 tasks at n = 4: cost-3 and cost-4 targets, 12 of 16 inputs seen, exact atlas costs.
- **Nets.** Spike 145's GD centred-output training, ported to n = 4: tanh, width 32, 4,000 steps, lr 0.3/α², output α·(g − g₀), 10 seeds, numpy seed 21_400 + α. Run at α ∈ {1, 3, 10, 30}. Only fitted nets are used.
- **Law.** Spike 210's model M4: P(f) ∝ exp(−β·C(f) − κ·K(f)) over the 16 completions, with the same erf-NNGP kernel completion, fitted with `cerp.loglin`.
- **Kernel share.** At each α, fitted on all tasks: I_K(α) = κ⁺·sd(K) / (β⁺·sd(C) + κ⁺·sd(K)), with the standard deviations taken over all candidate completions.
- **Held-out fitting.** As in Spike 210 (even/odd tasks).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H214.1 | Laziness shifts weight from cost to kernel | Spearman ρ(α, I_K) ≥ 0.8 over the 4 levels | ρ ≤ 0 |
| H214.2 | One two-term law at every α | held out, the two-term model beats the better single-term model by ≥ 0.02 nats/run at all 4 levels | the gain is ≤ 0 at ≥ 2 levels |
| H214.3 | Endpoints | β(α = 1) ≥ 1 and I_K(α = 30) ≥ 0.5 | neither holds |

Anything between the two bounds is NEITHER.

## Commands

```
python -m experiments.spike214 run
python -m experiments.spike214 analyse
```

## Note on H214.1 (recorded after the verdict)

The computed ρ is 0.79999999999999. The exact Spearman value for 4 levels with one adjacent swap is 1 − 6·2/(4·15) = 0.8, which is exactly the bar. The verdict is kept **as computed (NEITHER)**, and this note records that the shortfall is a floating-point artifact. The kernel share rises monotonically from α = 1 to 10 and is flat from 10 to 30 (0.644 → 0.632).
