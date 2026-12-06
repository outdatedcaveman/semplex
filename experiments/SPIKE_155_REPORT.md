# Spike 155: Is the flow's objective the ℓ₁ path norm? Exact minimum-path-norm completions at n = 4

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 152 (P280: the completion a net fits with the smallest *trained* weight norm is the nets' choice 2/3 of the time; circuit cost gets 1/6 with tie credit). **Gaps:** A3, E2 (a derivation).

## A derivation that predicts the objective

The reduced flow moves each hidden unit j by

  Δw_j = η ‖w_j⁰‖ · c_j / ‖c_j‖,  with c_j = sign(a_j) Σ (y − p) σ′(w_j·x + b_j)[x; 1].

Up to the factor |a_j|, c_j is the negative gradient of the logistic loss with respect to w_j. Normalising it *per unit* makes the update the **steepest-descent direction for the block norm max_j ‖Δw_j‖ / ‖w_j⁰‖**, an ℓ∞-over-units, ℓ₂-within-unit norm.

For linear predictors on separable data, steepest descent with respect to a norm ‖·‖ under the logistic loss converges in direction to the maximum-margin solution in that norm (Gunasekar, Lee, Soudry & Srebro 2018). Read in the network's (homogeneous, wide) function space, a block-ℓ∞ geometry on the units points to a bias toward the **dual block-ℓ₁ norm**: Σ_j |a_j| ‖w_j‖, the ℓ₁ **path norm**.

This is a heuristic transfer, not a proof. The flow is not linear in its parameters, and the readout is refit exactly. But it makes a sharp, testable prediction. The completion the flow (and the nets) select should be the one a two-layer net can realise with the **smallest ℓ₁ path norm at margin 1**. At n = 4 that completion can be computed *exactly*, as a linear program, without training anything.

## Design

- **Tasks.** Spike 139's 200 n = 4 tasks (12 of 16 inputs seen), its 1,000 flow runs and its 2,000 trained nets.
- **Unit dictionary.**
  - 4,000 directions (ŵ, b̂) uniform on the unit sphere in ℝ⁵ (seed 15,500).
  - Each direction appears at 4 scales r ∈ {1, 2, 4, 8}, giving 16,000 units φ_u(x) = tanh(r (ŵ·x + b̂)).
  - Each unit has path-norm cost r.
- **LP (per task).** Minimise Σ_u r_u (a_u⁺ + a_u⁻) over a_u⁺, a_u⁻ ≥ 0 and a free bias β, subject to yₓ (Σ_u (a_u⁺ − a_u⁻) φ_u(x) + β) ≥ 1 on the 12 seen inputs (y ∈ ±1). Solved with `scipy.optimize.linprog` (HiGHS).
  - The predicted completion is the sign of the optimal f on the 4 held-out inputs.
  - |f| < 1e-6 counts as a tie (½ credit).
- **Measures.**
  - `mode_match`: the share of tasks where the LP completion equals the nets' modal completion.
  - `bit_agree`: per held-out bit, agreement of all fitted nets with the LP prediction. It is compared with the same agreement for the flow majority (Spike 139's runs) and for the circuit majority (the majority over minimum-cost completions).
  - `lp_mincost`: the share of tasks whose LP completion has minimum circuit cost.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H155.1 | The minimum-ℓ₁-path-norm completion is the nets' choice | `mode_match` ≥ 0.80 | ≤ 0.665 (no better than P280's trained-norm proxy) |
| H155.2 | As a predictor of nets it is as good as the mechanism itself | `bit_agree`(LP) ≥ `bit_agree`(flow majority) − 0.01 | ≤ `bit_agree`(circuit majority) |
| H155.3 | It reproduces the Occam correlate | `lp_mincost` ≥ 0.85 | ≤ 0.64 (chance 0.54 + 0.10) |

Anything else is *neither*.

**Pre-stated reading.**
- **All held:** the objective is found. Nets, and the mechanism, select the minimum-ℓ₁-path-norm completion, and minimum circuit cost is its coarse shadow. With the steepest-descent derivation this gives the programme's central theorem target: the block-normalised residual-correlation flow implements ℓ₁-path-norm max-margin completion.
- **H155.1 broken:** the path-norm reading of the block geometry is wrong, or the dictionary approximation is too coarse.

## Commands

```
python -m experiments.spike155 run
python -m experiments.spike155 analyse
```

## Results

(to be filled after the run)
