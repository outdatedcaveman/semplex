# Spike 320: a near-atom density (Laplace β = 0.1): rescaling with a 1/β deficit, or an atom-like switch? (leaps L2, L5)

**Date:** 2026-12-28 · **Status:** pre-registered (no counted run yet) · **Follows:** Spike 318 (P501).

## Question

Spike 318 found that a Laplace(β = 0.5) prior gains a constant Δ ≈ w*·log(ρ_L(0)/ρ_U(0)) per irrelevant input over the uniform prior, slightly below that value: deficits 0.034 (AND) and 0.080 (XOR).

**Model of the deficit.** Admissible inert vectors have bounded total mass l₁ (at most the unit's margins). So ln P_L − ln P_U ≈ u·w*·log(ρ_L(0)/ρ_U(0)) − E[l₁]/β, and the deficit per input is the growth of E[l₁] per input divided by β. A density, however sharp, should then give **the same form with a deficit five times larger at β = 0.1**. An atom-like switch would instead make Δ grow like w*·log u.

**Predictions for β = 0.1** (log(ρ_L(0)/ρ_U(0)) = log 10.0 = 2.303):
- AND: Δ ≈ 2.303 − 5·0.034 = **2.13**;
- XOR: Δ ≈ 4.605 − 5·0.080 = **4.21**.

## Setup

- **Estimator.** The frozen `experiments/c/spike318_is.c` (common random numbers: uniform and Laplace from the same draws) with β = 0.1.
- **Tasks / range.** AND, XOR, u = 8…16, two seeds (320000 + 100·task + u, 320500 + 100·task + u), 10⁵ passing draws per cell.
- **Script.** `python -m experiments.spike320 run` / `analyse` → `experiments/results/spike320.json` (same analysis as Spike 318).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H320.1 | Density rescaling with a 1/β deficit | mean Δ (u = 9…16): AND in [1.85, 2.35] and XOR in [3.70, 4.65] | AND > 2.6 or XOR > 5.2 (above the density bound, atom-like), or AND < 1.4 or XOR < 2.8 |
| H320.2 | No log-u growth | slope of Δ on ln u: AND ≤ 0.6 and XOR ≤ 1.2 | AND ≥ 1.0 or XOR ≥ 2.0 |
| H320.3 | Precision | paired s.e. of mean Δ: AND ≤ 0.10 and XOR ≤ 0.20 | AND > 0.30 or XOR > 0.60 |

## Results

(none yet)
