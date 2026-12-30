# Spike 363: how post-fit drift removes a variable

**Date:** 2026-12-30 · **Status:** answered (HELD ×3) · **Follows:** Spike 358 (P544). After a net first fits, later changes to its completion remove essential variables 81:1. This is Proposal B of `research/NEXT_DIRECTIONS.md`.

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

Run on 2026-12-30 from the pre-registration commit (acd742f). Results: `experiments/results/spike363.json`, raw trajectories in `experiments/results/spike363_raw.npz`. The rerun reproduces Spike 358's training exactly (same seed; all 2000 nets fit by step 1600).

- **Events.** 85 variable drops between consecutive fitted checkpoints (Spike 358 counted 81 down versus 1 up from first fit to end).
  - Most fall early: 71 of 85 between steps 25 and 200.
- **Share change Δ (log share per checkpoint interval).**
  - Dropped inputs: median −0.103.
  - Kept inputs in the same events: median +0.012.
  - Baseline, inputs already inert in unchanged fitted intervals: median −0.077 (n = 1423).

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H363.1 | **HELD** | dropped inputs' share falls in 94.1 % of events | ≥ 70 % |
| H363.2 | **HELD** | median (Δ_dropped − Δ_kept) = −0.123 | ≤ −0.05 |
| H363.3 | **HELD** | Spearman ρ(margin log-growth, share loss) = 0.558 | ≥ 0.2 |

## What this means

- **Post-fit variable drops happen by relative decay, not cancellation.** At the interval where a completion stops depending on an input, that input's path-norm share falls in 94 % of cases, while the inputs that stay essential hold their share.
- **The decay is general, and the drop is a threshold crossing.** Inputs that are already inert keep losing share at nearly the same rate (−0.08 per interval) even when the function does not change. So the drift is a continuous, function-independent shrinking of unsupported weight mass. A completion changes when that shrinking pushes an input's effect below the sign threshold on some unseen cell.
- **It tracks margin growth (ρ = 0.56).** This is the signature expected from directional convergence to a max-margin solution under cross-entropy (Soudry et al. 2018; Lyu & Li 2020). P544's post-fit razor is that known implicit bias, measured here at the level of single completions on the exact atlas.
- **Toward θ_nv(t).** A share loss of about 0.08–0.10 nats per doubling of steps corresponds to share ∝ t^{−0.12…−0.14} for unsupported inputs. With a fixed sign threshold, the fraction of completions that have dropped an input should then grow roughly logarithmically in t. That is consistent with β's logarithmic annealing (Spike 224, P354). It is a candidate law, not a tested one.
- **Limitations.**
  - One recipe (plain GD, tanh, width 8, n = 4).
  - Path-norm share is one choice of measure.
  - Events concentrate early (steps 25–200), so the late-time rate is poorly sampled.
