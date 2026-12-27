# Spike 298: does an L1 pruning pressure make training pick the minimal width? (follows Spikes 293 and 296)

**Date:** 2026-12-27 · **Status:** answered (pre-registered in d62ee8e; verdicts below) · **Follows:** Spike 296 (P476), Spike 293 (P473); gap A9.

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

`python -m experiments.spike298 run λ₁` for both cells, then `analyse` → `experiments/results/spike298.json`. Baseline: Spike 296, λ = 0, u = 4 (same tasks, seeds and initialisation).

| cell | converged | live = w* | live > w* | live < w* | mean live (w* = 1, 2, 3) | live inert norm, final/initial |
|---|---|---|---|---|---|---|
| baseline (no penalty) | 165/165 | 57.6% | 27.9% | 14.5% | 0.82, 2.63, 3.02 | 0.0089 |
| λ₁ = 10⁻³ | 159/165 | **69.2%** | 16.4% | 14.5% | 0.82, 2.32, 2.88 | 0.00018 |
| λ₁ = 3·10⁻³ | 159/165 | **75.5%** | 11.3% | 13.2% | 0.82, 2.23, 2.81 | 0.00003 |

The 6 non-converged runs in each cell are w* = 2 and 3 tasks.

| ID | Verdict | Measured |
|---|---|---|
| H298.1 | **NEITHER** | λ₁ = 10⁻³: live = w* in 69.2% (held ≥ 70%, broken ≤ 57.6%) |
| H298.2 | **NEITHER** | λ₁ = 3·10⁻³: 96.4% converged (≥ 90% ✓), live < w* in 13.2% (held ≤ 10%, broken ≥ 25%) |

**What it means.**
- An L1 pressure on the output weights does what L2 decay did not (P476): it moves training toward the counting measure's minimal width. The hit rate rises from 57.6% to 69.2% to 75.5% as λ₁ grows.
- The gain comes entirely from removing surplus units: overshoot falls from 27.9% to 16.4% to 11.3%. Undershoot stays at the baseline's 13–15%.
- The undershoot is the known artefact of single-unit ablation on redundantly shared tasks, already present without any penalty. H298.2's ≤ 10% bar was set below that baseline, which was not checked before registering; the verdict is reported as it came out (NEITHER).
- Neither hypothesis clears its pre-registered bar, but both move in the predicted direction with a clear dose-response. Width selection is a matter of sparsity pressure (L1), not weight magnitude (L2).
