# Spike 282: an Arrhenius law for training plateaus? Plateau time versus codimension gap (Occam Correspondence OC2)

**Date:** 2026-12-27 · **Status:** pre-registered (this commit, before any analysis of plateau durations) · **Programme:** `research/OCCAM_CORRESPONDENCE.md`, OC2 · **Data:** Spike 281's frozen trajectories (`experiments/results/spike281.json`), no new training.

## Question

OC2 is the "reciprocity law" of the Occam Correspondence. The time a network spends on a plateau before jumping to the next stratum scales like exp(α · Δcodim), with α universal for the architecture. Codimension is measured by atlas circuit cost: P445 and P449 for formulas, P447 for linear networks.

## Data and quantities

- **Runs.** The 618 converged runs of Spike 281: MLP 4→8→1 tanh, full-batch GD.
- **Transitions.** Each transition from plateau i to plateau i+1 within a run.
  - Duration D_i is the length of plateau i in steps (≥ 50 by construction).
  - Gap Δ_i = cost(plateau i+1) − cost(plateau i).
  - The final plateau is excluded because it is truncated by the end of training.
- **Model.** Ordinary least squares, log D_i = c + α·Δ_i, over all transitions.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H282.1 | Arrhenius in codimension: log plateau time is linear in the codimension gap, with positive slope | R² ≥ 0.5 and α > 0 | R² < 0.2 or α ≤ 0 |
| H282.2 | Universality of α across targets | α fitted on cost-3-target runs and on cost-4-target runs agree within 25% of their mean, both > 0 | They differ by more than 50%, or either is ≤ 0 |

Between the bounds is NEITHER.
- Also reported: the mean log D for each Δ ∈ {0, 1, 2, 3}, and the number of transitions per Δ.

**What a verdict means.**
- **H282.1 holds:** waiting time encodes codimension, a dynamical reading of the counting law.
- **H282.1 breaks:** plateau times are governed by something other than the codimension gap, and OC2's "reciprocity" fails at its first instance.

## Results

(to be filled after the analysis)
