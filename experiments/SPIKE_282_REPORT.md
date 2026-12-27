# Spike 282: an Arrhenius law for training plateaus? Plateau time versus codimension gap (Occam Correspondence OC2)

**Date:** 2026-12-27 · **Status:** answered (pre-registered in 9647bf9; verdicts below) · **Programme:** `research/OCCAM_CORRESPONDENCE.md`, OC2 · **Data:** Spike 281's frozen trajectories (`experiments/results/spike281.json`), no new training.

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

`python -m experiments.spike282 run` → `experiments/results/spike282.json`. 2,324 transitions from 618 converged runs.

| ID | Verdict | Measured | Bar |
|---|---|---|---|
| H282.1 | **BROKEN** | α = 0.31 > 0, but R² = 0.088 | held R² ≥ 0.5; broken R² < 0.2 |
| H282.2 | **NEITHER** | α = 0.39 (cost-3 targets), 0.24 (cost-4 targets); relative difference 46% | held ≤ 25%; broken > 50% |

Mean log plateau duration by codimension gap Δ:

| Δ | −2 | −1 | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|---|
| transitions | 9 | 3 | 1,521 | 164 | 554 | 73 |
| mean log D | 5.09 | 5.23 | 5.19 | 5.04 | 5.91 | 6.00 |

**What it means.** Plateaus before a jump of 2–3 cost units (threshold function → cost-3 or cost-4) last about twice as long, e^0.7. But the gap explains only 9% of the variance in log duration, and plateaus before a 1-unit jump (cost 3 → 4) are not longer than same-cost moves. OC2's Arrhenius law in codimension is refuted in its first instance. Plateau times are dominated by something other than the codimension gap.
