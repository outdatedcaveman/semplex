# Spike 223: Which functional form of the cost does selection follow: path norm, margin, or log path norm?

**Date:** 2026-12-11 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 217, 221 and 222 (P346, P351, P352: P ∝ exp(−β·PN) with β ≈ 3.3; the recruitment and init-measure derivations of β refuted). **Gaps:** U1, E2.

## Why this test

The remaining derivation route is max-margin plus seed noise.
- Rich training maximises the normalised margin in the path norm (Chizat–Bach). With margin fixed at 1, the attainable normalised margin of a completion f is m(f) = 1/PN(f).
- If seeds land near the max-margin solution with noise on the margin, selection should be log-linear in **m = 1/PN**.
- A linear dependence on PN, or on log PN (a power law), would favour other mechanisms.

All three forms have one parameter, so they compete fairly on existing data.

## Design

- **Data.** The 16 net sets already fitted:
  - Spike 139 (Adam tanh);
  - Spikes 215 and 214 (GD at widths 4–64; α = 1, 3, 10, 30);
  - Spike 221 (Adam ReLU, ReLU-dictionary PN);
  - Spike 222 (init scales a = 0.25–1.0).
- **Models**, each one-parameter and log-linear over the 16 completions per task:
  - F_PN: feature −PN;
  - F_M: feature 1/PN;
  - F_LOG: feature −log PN.
- **Fitting.** Even/odd held-out fitting as in Spike 210; the score is held-out log-likelihood per run.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H223.1 | Margin form beats the linear path-norm form in the rich regime (Adam tanh, GD α = 1 widths 4–64, ReLU, a ≤ 0.5) | F_M ≥ F_PN + 0.01 in ≥ 2/3 of these sets | F_PN ≥ F_M + 0.01 in ≥ 2/3 |
| H223.2 | The best form is the same across all 16 sets | one form is best (or within 0.005 of best) in ≥ 14 of 16 | each form is best in ≥ 3 sets |

Anything between the two bounds is NEITHER.
