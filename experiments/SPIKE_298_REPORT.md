# Spike 298: does an L1 pruning pressure make training pick the minimal width? (follows Spikes 293 and 296)

**Date:** 2026-12-27 · **Status:** pre-registered (no run yet) · **Follows:** Spike 296 (P476), Spike 293 (P473); gap A9.

## Question

Training orders tasks by width exactly as counting does, but hits the minimal live width only 55–62% of the time, and L2 weight decay does not change that (P476). The counting measure's Occam choice is a *minimal number of neurons*. An L1 penalty on the output weights is the standard sparsity pressure that switches units off. Does it bring training onto the minimal width?

## Setup

- **Training.** As in Spike 296 (frozen `experiments/spike296.py`: task list, initialisation, data, liveness, norms), u = 4. The only change is that L2 decay is replaced by an L1 penalty λ₁‖W₂‖₁ on the output weights, applied as a subgradient step: W₂ ← W₂ − lr·(g + λ₁·sign(W₂)).
- **Cells.** λ₁ ∈ {10⁻³, 3·10⁻³}, 165 runs each (55 tasks × 3 seeds), the same seeds as Spike 296.
- **Script.** `python -m experiments.spike298 run L1` writes `experiments/results/spike298_l1_{L1}.json`; `python -m experiments.spike298 analyse` writes `experiments/results/spike298.json`. Spike 296's λ = 0, u = 4 cell is the baseline (57.6%).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H298.1 | L1 output pressure selects the minimal width (λ₁ = 10⁻³) | live = w* in ≥ 70% of converged runs | ≤ 57.6% (no better than baseline) |
| H298.2 | Stronger pressure does not undershoot: at λ₁ = 3·10⁻³, runs still converge and live < w* stays rare | ≥ 90% converged and live < w* in ≤ 10% of converged runs | < 70% converged, or live < w* in ≥ 25% |

Between the bounds is NEITHER. If fewer than half the λ₁ = 10⁻³ runs converge, H298.1 is NO VERDICT.

**What a verdict means.**
- **H298.1 held:** the missing ingredient for matching the counting measure's width choice is a sparsity (L1) pressure, not an L2 one.
- **H298.1 broken:** even explicit unit sparsity does not bring gradient descent onto the minimal width at this scale.

## Results

(none yet)
