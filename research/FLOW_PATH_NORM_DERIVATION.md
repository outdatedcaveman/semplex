# Why the reduced flow should prefer small ℓ₁ path norm: a derivation sketch and its assumptions

**Status:** derivation sketch (not a proof). Tested empirically in Spikes 155, 159 and 160 (P282, P286). Written 2026-12-06.

## Setting

A two-layer net f(x) = Σⱼ aⱼ σ(wⱼ·x̃) + β, with x̃ = [x; 1], trained on seen inputs S with logistic loss ℓ.

The reduced flow (Spike 132) does two things:
- it refits the readout a exactly;
- it moves each unit by Δwⱼ = η‖wⱼ⁰‖ · cⱼ/‖cⱼ‖, where cⱼ = sign(aⱼ) Σ_{x∈S}(y − p)σ′(wⱼ·x̃)x̃.

## Step 1: the flow is steepest descent in a block geometry

The gradient of the loss with respect to wⱼ is gⱼ = −aⱼ Σ (y − p)σ′(wⱼ·x̃)x̃ = −|aⱼ| cⱼ.

Steepest descent with respect to the norm ‖Δ‖_B = maxⱼ ‖Δwⱼ‖/‖wⱼ⁰‖ (an ℓ∞-over-units, ℓ₂-within-unit norm) solves

  min_Δ ⟨g, Δ⟩ subject to ‖Δ‖_B ≤ η.

The constraint decouples across units, so each block is solved separately: Δwⱼ = −η‖wⱼ⁰‖ gⱼ/‖gⱼ‖ = η‖wⱼ⁰‖ cⱼ/‖cⱼ‖. This is **exactly** the flow's update. The block norm's dual is ‖g‖_B* = Σⱼ ‖wⱼ⁰‖ ‖gⱼ‖, an ℓ₁-over-units norm.

## Step 2: steepest descent on separable logistic loss tends to max-margin in the descent norm

For *linear* predictors on separable data, steepest descent with respect to any norm ‖·‖ under the logistic loss converges in direction to the maximum-margin separator for that norm (Gunasekar, Lee, Soudry & Srebro, ICML 2018).

## Step 3: transfer to the network (the heuristic step)

Treat the network in its "function-space" coordinates: the features σ(wⱼ·x̃) weighted by aⱼ.

- At wide width and small steps, the first-layer motion that the block geometry penalises least is the one whose ℓ₁-over-units budget is smallest.
- For positively homogeneous units, rescaling invariance identifies this budget with the **ℓ₁ path norm** Σⱼ|aⱼ|‖wⱼ‖ (the variation norm of the function).
- So the predicted end state is the minimum-path-norm interpolant at margin 1. At n = 4 it is computed exactly by the LP of Spike 155.

## Where the argument is not rigorous

1. **Non-linearity in the parameters.** Step 2 holds for linear models. The network is linear in a but not in w, and the exact readout makes a a function of w.
2. **Homogeneity.** The path-norm identification needs σ(λz) = λσ(z). tanh is not homogeneous: it saturates. Spike 160 tests the ReLU case.
3. **Finite time.** The max-margin limit is reached only as t → ∞. The flow runs 300 steps and the nets 3,000. Spike 160 tests other margins.
4. **Adam.** Real nets use Adam, whose per-coordinate scaling corresponds to an ℓ∞ geometry over all coordinates. The dual of that is ℓ₁ *within* units too. Spike 160 tests this variant.

## Empirical status

| test | result |
|---|---|
| LP (ℓ₁ path norm, tanh dictionary) vs AdamW tanh nets, n = 4 | 76.5% modal match; 0.870 per-bit (flow: 0.889) (P282) |
| finer dictionary / wider nets | no improvement; ceiling ≈ 76% (P286) |
| ReLU / Adam-geometry / margin variants | Spike 160 |

## What a proof would need

A theorem of the form: *for two-layer nets with positively homogeneous activation, the block-normalised flow with exact readout, started at small initialisation, converges in direction to a KKT point of min Σⱼ|aⱼ|‖wⱼ‖ subject to margin constraints.*

This is close to the known results for gradient flow on homogeneous nets (Lyu & Li 2020; Chizat & Bach 2020), which give KKT points of the ℓ₂ max-margin problem. The block normalisation would change the norm. The natural route is to adapt Lyu & Li's argument from ℓ₂ geometry to the block geometry of Step 1.
