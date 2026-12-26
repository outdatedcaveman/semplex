# Spike 215: Does β fall with width, as the basin-volume derivation predicts?

**Date:** 2026-12-10 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 214 (P344: one law at every α), Spike 210 (P340). **Theory:** `research/DERIVATION_SELECTION_LAW.md` Step 3 (β = −log ρ, where ρ is the per-unit recruitment probability, so β falls with width) and Step 1 (κ = log((1 − p)/p) under independent flips). **Gaps:** U1, E2.

## Design

- **Tasks.** Spike 139's 200 tasks at n = 4, with exact costs.
- **Training.** Spike 214's GD trainer at α = 1 (rich), widths M ∈ {4, 8, 16, 32, 64}, 10 seeds, numpy seed 21_500 + M.
- **Laziness control.** The readout initial std is 0.5·√(32/M), so the initial output scale does not grow with width. Without this, a wider net is lazier and β would fall for the wrong reason.
- **Law.** Spike 210's two-term M4, fitted on all tasks at each width; the kernel share is computed as in Spike 214. Only fitted nets are used.
- **Flip check (Step 1).** Uses Spike 214's α = 30 nets (no new runs):
  - p = the mean per-bit disagreement with the kernel completion over held-out bits;
  - κ_pred = log((1 − p)/p);
  - κ_fit = the κ of the kernel-only model (P ∝ exp(−κ·K)) fitted on the same nets.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H215.1 | β falls with width at fixed laziness | Spearman ρ(M, β) ≤ −0.8 over the 5 widths | ρ ≥ 0 |
| H215.2 | The effect is large, not marginal | β(4)/β(64) ≥ 1.5 | β(4)/β(64) ≤ 1.0 |
| H215.3 | The kernel term is the independent-flip model | \|κ_fit − κ_pred\| ≤ 0.3 | > 0.6 |

Anything between the two bounds is NEITHER. Verdicts compare rounded values (6 decimals), to avoid Spike 214's floating-point artifact at the bar.

## Commands

```
python -m experiments.spike215 run
python -m experiments.spike215 analyse
```

## Note on H215.3 (recorded after the verdict)

The gap is exactly 0, and that is not an empirical result. A Gibbs model exp(−κ·Hamming distance) over *all* 2^h completions factorises into independent Bernoulli flips. Its maximum-likelihood κ is therefore identically logit(1 − p). H215.3 was a tautology, and its HELD verdict carries no evidence. The real consequence is for the derivation: Step 1's independence "assumption" is not an assumption at all. It is what the kernel term of the law means.
