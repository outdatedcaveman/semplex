# Spike 363: how post-fit drift removes a variable

**Date:** 2026-12-30 · **Status:** pre-registered · **Follows:** Spike 358 (P544). After a net first fits, later changes to its completion remove essential variables 81:1. This is Proposal B of `research/NEXT_DIRECTIONS.md`.

**Prior art (AGENTS rule 9).** Under cross-entropy, gradient descent on separable data converges in direction to a max-margin solution (Soudry et al. 2018; Lyu & Li 2020, for homogeneous nets). For an input the data does not need, the max-margin direction puts relatively less weight on it, so a relative decay is the expected mechanism. This spike measures whether that relative decay actually happens at the moments variables drop, on the exact atlas. It does not claim a new mechanism.

## Question

When a fitted net's completion stops depending on input i, how does it happen?
- **Relative decay.** The weight mass on i shrinks relative to the inputs the data supports.
- **Cancellation.** The weights on i stay about the same size but realign, so that their effects cancel at the sign level.

## Design

- **Training.** Spike 358's recipe exactly: Spike 139's 200 tasks × 10 seeds, tanh, width 8, plain GD with lr 1.0 and no weight decay, seed 35800, checkpoints at steps 25 … 10000. At each checkpoint record:
  - the net's function;
  - whether it fits;
  - first-layer weights W1, readout W2;
  - the minimum seen-cell margin m = min over seen x of (2y − 1)·z(x).
- **Input share.** s_i = Σ_h |W2_h|·|W1_{h,i}|, the path norm through input i. share_i = s_i / Σ_j s_j.
- **Events.** For each net and each pair of consecutive checkpoints (t₁, t₂) at which it fits, an event is a change in which the essential-variable set at t₂ is a strict subset of the set at t₁. Essential variables are the variables in the ANF.
  - Dropped inputs D = V₁ ∖ V₂; kept inputs = V₂.
  - Δ = log share(t₂) − log share(t₁).
- **Baseline (descriptive).** Over intervals in which a fitted net's function does not change, Δ for inputs that are inert at both ends.
- **Gate.** If there are fewer than 30 events, all hypotheses are NEITHER.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H363.1 | Dropped inputs lose share during the event interval | the mean Δ over a dropped input is < 0 in ≥ 70 % of events | ≤ 50 % |
| H363.2 | They lose share faster than kept inputs | median over events of (mean Δ_dropped − mean Δ_kept) ≤ −0.05 | ≥ 0 |
| H363.3 | The loss tracks margin growth | Spearman ρ(log m(t₂)/m(t₁), −mean Δ_dropped) over events ≥ 0.2 | ≤ 0.05 |

Outcomes between the bounds are NEITHER. If H363.1 is broken, the drops are by cancellation, not relative decay.

## Results

(to be filled after the run)
