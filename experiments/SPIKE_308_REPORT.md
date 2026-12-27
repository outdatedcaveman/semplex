# Spike 308: do irrelevant inputs make gradient descent find simpler circuits? (leap L1: irrelevance-induced Occam)

**Date:** 2026-12-27 · **Status:** answered (verdicts below) · **Follows:** Spikes 293, 296 (P473, P476); Theorems 6–7; `research/LEAPS.md` (L1).

## Question (the leap)

The counting laws give the uniform-measure volume ratio between a minimal-width solution and one with k surplus neurons: it grows like (2W+1)^{ku} (grid) or (u!)^{k} (real weights) as u irrelevant inputs are added. If learners follow volume even partly, as the simplicity-bias literature argues for random-init networks, then **adding irrelevant input dimensions should push gradient descent toward the minimal circuit**. That is the opposite of the usual reading of irrelevant features as pure noise. Spike 296 shows a faint hint (live = w*: 57.6% at u = 4, 62.4% at u = 6).

## Setup

- **Training.** Spike 296's exact procedure: width-8 tanh MLP, 55 atlas tasks (w* = 1, 2, 3), 3 seeds, full-batch GD, lr 0.05, 30,000 steps, init 0.05, no penalty (λ = 0), initialisation seed 29600 + u. The code is copied into `experiments/spike308.py` with its own output paths.
- **Cells.** New runs at u = 0 and u = 2. The u = 4 and u = 6 cells are Spike 296's frozen λ = 0 results (same code and seeding scheme).
- **Statistic.** Fraction of converged runs with live width = w*, and fraction with live width > w* (overshoot).
- **Script.** `python -m experiments.spike308 run U` → `experiments/results/spike308_u{U}.json`; `python -m experiments.spike308 analyse` → `experiments/results/spike308.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H308.1 | Irrelevant inputs raise the minimal-width rate | live = w* fraction is non-decreasing over u = 0, 2, 4, 6, and f(6) − f(0) ≥ 0.08 | f(6) ≤ f(0) |
| H308.2 | …by removing surplus units | overshoot fraction at u = 6 is ≤ that at u = 0 minus 0.05 | overshoot at u = 6 ≥ that at u = 0 |

Between the bounds is NEITHER.

**What a verdict means.**
- Held: irrelevant inputs act as an Occam pressure on gradient descent, as the volume laws predict. That would suggest a new regulariser: pad the input with dummy dimensions.
- Broken: training does not follow the volume law's u-dependence, so the counting Occam prior and GD's bias separate along u.

## Results

New cells u = 0, 2 (`python -m experiments.spike308 run U`); u = 4, 6 from Spike 296's frozen λ = 0 cells; `analyse` → `experiments/results/spike308.json`. All 660 runs converged.

| u | live = w* | overshoot (live > w*) | undershoot |
|---|---|---|---|
| 0 | 59.4% | 28.5% | 12.1% |
| 2 | 58.8% | 32.1% | 9.1% |
| 4 | 57.6% | 27.9% | 14.5% |
| 6 | 62.4% | 29.7% | 7.9% |

| ID | Verdict | Measured |
|---|---|---|
| H308.1 | **NEITHER** | not monotone; f(6) − f(0) = +0.03 (held needs ≥ 0.08 and monotone; broken needs f(6) ≤ f(0)) |
| H308.2 | **BROKEN** | overshoot 29.7% at u = 6 ≥ 28.5% at u = 0 |

**What it means.**
- *Leap L1 is not supported.* Irrelevant inputs do not push gradient descent toward the minimal circuit at u ≤ 6; the minimal-width rate stays near 60%.
- *The informative part: gradient descent and the volume razor separate along u.* Under the uniform weight measure, a network with one surplus *used* unit loses a factor of about u! in volume relative to a minimal one (Theorem 7). A learner that followed volume would move toward minimal width as u grows. Gradient descent does not move.
- That is a quantitative point against reading SGD as a Bayesian (volume) sampler in this regime. It is consistent with Spike 296: GD actively strips inert weights from the units it uses, so the irrelevant dimensions never enter its choice of mechanism.

