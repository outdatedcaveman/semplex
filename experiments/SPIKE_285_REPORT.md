# Spike 285: is the local learning coefficient a circuit-complexity meter? (Occam Correspondence OC3)

**Date:** 2026-12-27 · **Status:** answered (pre-registered in 9647bf9; verdicts below) · **Programme:** OC3.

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

`python -m experiments.spike285 run` → `experiments/results/spike285.json`.
- All 221 tasks converged to their target.
- No negative LLC estimates (0%).

| ID | Verdict | Measured | Bar |
|---|---|---|---|
| H285.1 | **BROKEN** | Spearman ρ(λ̂, cost) = 0.44 | held ≥ 0.8; broken < 0.6 |
| H285.2 | **NEITHER** | means 1.36 / 3.00 / 3.29 (cost 1 / 3 / 4), increasing; cost-3 residual from the 1–4 line = 18% of range | held ≤ 10%; broken > 30% or not increasing |

| cost | tasks | mean λ̂ | sd |
|---|---|---|---|
| 1 | 15 | 1.36 | 0.29 |
| 3 | 128 | 3.00 | 0.44 |
| 4 | 78 | 3.29 | 0.41 |

Diagnostics (post hoc, reported for interpretation):
- Restricted to cost 3 versus 4, ρ = 0.29.
- λ̂ correlates with the residual loss at w*: ρ(λ̂, L(w*)) = −0.64. Cost-1 solutions sit at higher residual loss (mean 2.1e-5) than cost-3 (3.9e-6) and cost-4 (1.4e-6). The estimate therefore partly reflects how deep training went, a known sensitivity of LLC estimation at unconverged points.

**What it means.**
- The LLC separates threshold functions (cost 1) cleanly from the rest, and its means rise with cost.
- Within the dominant cost-3 and cost-4 classes it barely distinguishes them, so it is not a circuit-complexity meter at this precision. OC3 is refuted in its affine-meter form.
- The cost-1 and cost-3 means are numerically close to the costs themselves (1.36, 3.00), a coincidence to check, not a finding.
- A depth-matched comparison would separate the residual-loss confound from cost: train every task to the same L(w*). That is a new spike.
