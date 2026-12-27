# Spike 285: is the local learning coefficient a circuit-complexity meter? (Occam Correspondence OC3)

**Date:** 2026-12-27 · **Status:** pre-registered (this commit, before any run) · **Programme:** OC3.

## Question

OC3 says that for networks of fixed architecture, the local learning coefficient (LLC) λ̂ at a trained solution computing f is an affine function of f's minimal circuit cost. If so, sampling the LLC would measure circuit complexity. Spike 276 found 2λ = codimension for reduced-rank regression (with Treisman 2026), and formulas have codimension L + 1 (P445, P449).

## Setup

- **Tasks.** One representative per n = 4 atlas NPN class of cost 1 (15 classes), 3 (128) and 4 (78): 221 tasks.
- **Training.** As in Spike 281: MLP 4→8→1 tanh (d = 49 parameters), full-batch GD on the 16-row truth table, MSE to ±1 targets, init N(0, 0.05²), lr 0.05, 30,000 steps, seed 0. Only tasks whose final computed function is the target are kept.
- **LLC estimator** (Lau et al. 2024, "the local learning coefficient"):
  - λ̂ = nβ·(E_SGLD[L(w)] − L(w*)) with β = 1/log n and nominal sample size n = 1,000. The truth table is the population, so L is the exact population MSE.
  - SGLD samples exp(−nβL(w) − (γ/2)‖w − w*‖²) with γ = 100, step ε = 1e-4, 4 chains × 3,000 steps, the first 1,000 discarded.
  - Gradients are full-batch.
  - The same hyperparameters are used for every task, fixed in advance.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H285.1 | The LLC orders tasks by circuit cost | Spearman ρ(λ̂, cost) ≥ 0.8 over all kept tasks | ρ < 0.6 |
| H285.2 | The relation is affine | The mean λ̂ per cost (1, 3, 4) lies on a line: the residual of the cost-3 mean from the line through the cost-1 and cost-4 means is ≤ 10% of the cost-1-to-cost-4 range | Residual > 30% of the range, or the means are not increasing in cost |

Between the bounds is NEITHER.
- Also reported: λ̂ per cost class (mean and sd), the fraction of negative estimates (a diagnostic of a poorly localised SGLD), and the kept-task count.

**What a verdict means.** H285.1 holding would make singular learning theory a complexity meter on this testbed. Breaking it means the LLC of trained networks tracks something other than circuit cost (or the estimator fails here; the diagnostics will say which).

## Results

(to be filled after the run)
