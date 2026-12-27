# Spike 296: are inert weights suppressed, and does weight decay make training pick the minimal width? (follows Spike 293)

**Date:** 2026-12-27 · **Status:** pre-registered (no run yet) · **Follows:** Spike 293 (P473); gap A9; Theorems 3–7 of `research/NETWORK_CODIMENSION.md`.

## Question

Spike 293 left two things open:
1. Live units' inert/relevant weight ratio was 3.5·10⁻⁴. That could be **active suppression** (inert weights driven below their initial size) or **non-growth** (inert weights stay at initialisation while relevant ones grow).
2. Training reached live width = w* in 54.7% of runs (NEITHER).

The counting theorems say needed neurons carry bounded inert mass, and the counting measure prefers minimal width. Weight decay is the simplest explicit pressure toward small solutions. Does it move training onto the counting measure's minimal-width choice?

## Setup

- **Training.** As in Spike 293: tanh MLP with 8 hidden units, full-batch GD on all 2^{4+u} rows, lr 0.05, 30,000 steps, init N(0, 0.05²), MSE to ±1 targets. The only change is a weight-decay term λ‖W₁‖² + λ‖W₂‖² (biases excluded).
- **Tasks.** All 15 atlas tasks with w* = 1, plus 20 each with w* = 2 and w* = 3, drawn with seed 296. 55 tasks × 3 seeds = 165 runs per cell.
- **Cells.** λ ∈ {0, 10⁻³} × u ∈ {4, 6}.
- **Recorded per run.** Convergence (every sign correct), live width (single-unit ablation to the mean, as in Spike 293), and per unit the inert and relevant ℓ₂ norms at initialisation and at the end.
- **Script.** `python -m experiments.spike296 run LAMBDA U` writes `experiments/results/spike296_l{LAMBDA}_u{U}.json`; `python -m experiments.spike296 analyse` writes `experiments/results/spike296.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H296.1 | Active suppression: live units' inert weights shrink below initialisation (λ = 0, u = 4) | median final/initial inert ℓ₂ norm over live units ≤ 0.5 | ≥ 0.9 |
| H296.2 | Live units still ignore inert inputs at u = 6 (λ = 0) | median inert/relevant ℓ₂ ratio over live units ≤ 0.10 | ≥ 0.30 |
| H296.3 | Weight decay makes training pick the minimal width (λ = 10⁻³, u = 4) | live = w* in ≥ 60% of converged runs | ≤ 25% |

Between the bounds is NEITHER.
- Also reported for every cell: convergence rate, live = w* rate, mean live width by w*, and the dead units' norm ratios.
- If fewer than half of the λ = 10⁻³ runs converge, H296.3 is NO VERDICT.

**What a verdict means.**
- H296.1 held: gradient descent actively removes inert weights from the units it uses, the dynamical form of "needed neurons absorb no inert weights".
- H296.1 broken: the Spike 293 ratio was non-growth only.
- H296.3 held: an explicit L2 Occam pressure brings training onto the counting measure's minimal-width choice.
- H296.3 broken: even with weight decay, training spreads tasks over more units than the counting prior prefers.

## Results

(none yet)
