# Spike 255: Does normalisation move an MLP's energy from the path norm towards sensitivity? And do transformers pick the minimum-degree interpolator?

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any analysis) · **Follows:** `research/TRANSFORMER_BASIS.md`, predictions 1 and GOTU.

## Design

This is a reanalysis; there is no new training.

- **(a) Normalisation.** Spike 252's 16k-step completions of the unnormalised MLP (U) and of the normalised MLPs at output scales 2, 4 and 8 (200 n = 4 tasks × 10 seeds). For each arm, Δ = ll(L_PN) − ll(L_TV), held out (Spike 210 split).
- **(b) Minimum-degree interpolator (MDI).** For each task, the MDI is the candidate completion that lexicographically minimises its Fourier level energies (W₄, then W₃, then W₂, then W₁) of the ±1 function. The MDI rate is the share of fitted runs that pick an MDI.
  - Transformers: Spike 228 (100 tasks × 5 seeds).
  - MLPs: Spike 139's nets on the same 100 tasks.
  - Chance: the mean over tasks of (#MDI candidates / 16).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H255.1 | Normalisation moves the energy towards sensitivity | Δ(U) − mean(Δ(N2), Δ(N4), Δ(N8)) ≥ 0.30 | ≤ 0 |
| H255.2 | Transformers are minimum-degree interpolators more than MLPs | MDI rate(TF) − MDI rate(MLP) ≥ 0.05 | ≤ 0 |

Anything between the bounds is NEITHER.
