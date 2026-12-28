# Spike 325: the mechanism of the parity-gap learning effect: do units with more slack keep more inert weight? (leap L3)

**Date:** 2026-12-28 · **Status:** answered (BROKEN, BROKEN, NEITHER) · **Follows:** Spike 322 (P504).

## Question

Spike 322 found that gradient descent keeps about 30% more weight on irrelevant inputs for parity-gap tasks, with confounds controlled. In the threshold model, absorption happens because a unit has **slack**: its pre-activation skips values near the threshold on the rows that matter (Theorem 15, the slack region). The smooth-network analogue of slack is a unit's **relevant margin**, the smallest |pre-activation| over relevant inputs divided by its relevant weight norm. A unit with a large margin sits in tanh's flat region, so gradient descent pushes its inert weights down less.

**Mechanism hypothesis.**
1. Across live units, inert weight grows with relevant margin.
2. Parity-gap tasks produce larger-margin units.
3. Margin accounts for most of the group effect.

## Setup

- **Training.** Spike 322's tasks, matching and procedure at u = 2, with new initialisation seeds (32502). For each live unit: ratio = ‖inert‖/‖relevant‖ and normalised margin = min over the 16 relevant inputs of |w_rel·x + b| / ‖w_rel‖.
- **Analysis.** Spearman ρ(ratio, margin) over all live units of converged runs, with a unit-level permutation p. Then the median margin by group. Finally the regression log ratio ~ group, and log ratio ~ group + log margin, comparing the group coefficients.
- **Script.** `python -m experiments.spike325 run` / `analyse` → `experiments/results/spike325.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H325.1 | Slack holds inert weight | ρ(ratio, margin) ≥ 0.2 and p < 0.01 | ρ ≤ 0 |
| H325.2 | Parity-gap tasks make larger-margin units | median margin ratio A / N ≥ 1.10 | ≤ 1.00 |
| H325.3 | Margin mediates the group effect | the group coefficient shrinks by ≥ 50% when log margin is added (and is positive without it) | it shrinks by ≤ 10% |

Otherwise NEITHER.

## Results

Run 2026-12-28 (`experiments/results/spike325.json`, raw `spike325_runs.json`), 1,424 live units in converged runs.

| ID | Verdict | Measured |
|---|---|---|
| H325.1 | **BROKEN** | ρ(ratio, margin) = −0.044 (p = 0.95) |
| H325.2 | **BROKEN** | median margin A / N = 0.042 / 0.070 = 0.60 |
| H325.3 | **NEITHER** | group coefficient 0.080 → 0.068 with log margin (shrinks 15%) |

**Reading.**
- The slack-as-margin mechanism is refuted. Live units on parity-gap tasks have *smaller* relevant margins, and inert weight does not track margin.
- Whatever makes gradient descent keep more inert weight on parity-gap tasks, it is not that those units sit in tanh's flat region.
- *Replication (post hoc, not a verdict):* on these new seeds Spike 322's stratified statistic is 1.23 (run-level permutation p = 0.027). The effect replicates in direction, somewhat weaker than 1.32.
- A smaller margin with more retained inert weight points to the opposite picture: units close to their decision boundary on some relevant rows, where the inert inputs' contribution is partly cancelled rather than suppressed.
- The threshold-model notion of slack (a gap in the attained pre-activation values) has no direct smooth analogue in margin. The link between the inert spectrum and learning stays empirical.
