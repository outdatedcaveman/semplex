# Spike 232: Does factor complexity add to an n-gram law once the fit is penalised? (R1 follow-up)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any analysis) · **Follows:** Spike 231 (P361). There the pre-registered test of "complexity adds to Markov" (H231.2) came out BROKEN, but its unpenalised maximum-likelihood fit diverged under separation (θ_FC 20.2 on one fold, 0.69 on the other). This spike repeats the comparison with a fit that always exists. Spike 231's verdict stays as recorded.

## Design

- **Data.** Reanalysis only: Spike 231's GRU continuations, features FC and MK, and even/odd task split.
- **Fit.** Each feature is z-scored using the fitting fold's candidates. The objective is the NLL summed over decisions plus ½λ‖θ‖², minimised by Newton's method. The primary λ is 1.0; λ = 0.1 and λ = 10 are the sensitivity checks. Uniform has no parameters.
- **Laws.** As in Spike 231: L_MK, L_FC, L_BOTH.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H232.1 | Complexity adds to the n-gram law (λ = 1) | ll(L_BOTH) − ll(L_MK) ≥ 0.10 nats/decision | < 0.03 |
| H232.2 | Complexity alone rivals the n-gram law (λ = 1) | ll(L_FC) − ll(L_MK) ≥ −0.10 | ≤ −0.50 |
| H232.3 | Robustness | H232.1's verdict is the same at λ = 0.1 and λ = 10 | Its verdict changes at either λ |

Anything between the bounds is NEITHER.
