# Spike 320: a near-atom density (Laplace β = 0.1): rescaling with a 1/β deficit, or an atom-like switch? (leaps L2, L5)

**Date:** 2026-12-28 · **Status:** answered (HELD ×3) · **Follows:** Spike 318 (P501).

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

Run 2026-12-28 (`experiments/results/spike320.json`), 36 cells.

| task | predicted Δ | mean Δ (u = 9…16) | paired s.e. | slope on ln u | density bound w*·2.303 |
|---|---|---|---|---|---|
| AND | 2.13 | **1.91** | 0.04 | +0.07 | 2.30 |
| XOR | 4.21 | **4.26** | 0.03 | +0.68 | 4.61 |

| ID | Verdict | Measured |
|---|---|---|
| H320.1 | **HELD** | 1.91 in [1.85, 2.35]; 4.26 in [3.70, 4.65] |
| H320.2 | **HELD** | slopes +0.07 and +0.68 (bars 0.6 and 1.2) |
| H320.3 | **HELD** | s.e. 0.04 and 0.03 |

**Reading.**
- A near-atom density (ρ(0) ten times the uniform's) still behaves as a rescaled factorial razor: a constant gain per input, below the density bound, with no log-u growth.
- The 1/β deficit model predicted XOR almost exactly (4.21 against 4.26). For AND the deficit is larger than predicted (0.39 against 0.17), so the first-order model of E[l₁] underestimates the single-unit case at sharp β.
- Single AND increments scatter widely (1.05 to 2.83); the telescoped mean is precise.
- Together with Spike 318: the razor's form changes only with a true atom.
