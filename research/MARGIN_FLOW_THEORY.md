# The selection law as the margin flow's distribution over KKT points (2026-12-12)

**Status:** conjecture, under test in Spikes 234 onwards. It is written down before the tests so that it can be refuted.

## The claim

For an architecture A trained by gradient flow on an exponential-tailed loss (logistic or cross-entropy), unseen inputs are completed by sampling

  P(f) ∝ exp(−β(τ) · R_A(f)),

with two ingredients:

- **R_A(f), the representation cost:** the minimum squared parameter norm with which A computes f. For two-layer homogeneous nets at balanced scaling, R_A is exactly 2·PN(f), the ℓ₁ path norm. That is the energy of P346–P353.
- **β(τ), the directional convergence:** the extent to which the flow has converged in direction, at flow time τ = lr·t.

The mechanism: after the seen data are fitted, the logistic gradient does not vanish. The parameters grow, and their direction converges to a KKT point of min ‖θ‖² subject to margins ≥ 1 (Lyu & Li 2020; Soudry et al. 2018 for linear models). Convergence is slow, logarithmic in τ. Held-out labels can flip late, whenever the current direction's nearest KKT point changes. Different seeds converge to different local KKT points. The distribution over them, weighted by basin volume, is the law, and β∞ is finite because the KKT points are local, not global.

## What this explains

- **Why the energy is the path norm for MLPs** (P346–P353) and something else for transformers (P357, P360) and GRUs (P361–P363): each architecture has its own representation cost.
- **Why β depends only on τ = lr·t** (P359): β is a property of the gradient flow, not of the optimiser's step count.
- **Why β rises sub-logarithmically and saturates** (P354, P356): directional convergence is O(1/log τ).
- **Why an inherited init does not help** (P358): long margin flow forgets init except for which basin it picks, and the energy belongs to the architecture.
- **Why selecting among seeds cannot beat their consensus** (P343): seeds are samples from the KKT distribution.
- **Why weight sharing helps out-of-distribution** (Karpathy-100K: a 10-step looped transformer at 100K parameters beats a 260K transformer on a shifted held-out set): tying weights lowers the representation cost of iterative, algorithmic functions.

## Risky predictions (each falsifiable)

1. **Squared loss freezes β (Spike 234).** With squared loss the gradient vanishes at interpolation, so there is no margin flow, and β stops rising once the data are fitted.
2. **Measured representation cost explains transformers (Spike 235).** A transformer's R_A(g), measured as the minimum weight norm found by weight-decayed training to compute g exactly, predicts its completions better than any hand-made smoothness cost (P360: total variation reaches 1.17 nats/run against 1.77 for the MLP).
3. **Weight tying moves the energy (later).** A looped (weight-tied) transformer's completions move from smoothing (total variation) towards short-algorithm costs (path norm / factor complexity).
4. **β(τ) = β∞ − c / log τ (later, prospectively).**

## The lever this gives F2

Once training is long, the law's sampling distribution is set by R_A, not by init. To change what a learner generalises to, change its representation cost: by architecture (weight tying, recurrence) or by a reparameterisation whose min-norm solutions match the task family's description length. Changing the init does not do it.

## Results so far

- **Prediction 1 HELD** (Spike 234, P364): squared loss freezes β at interpolation (1.63 at every checkpoint), while logistic β rises to 3.50.
- **Prediction 2 BROKEN as operationalised** (Spike 235, P365):
  - the measured weight norm recovers the MLP energy (ρ 0.97 with PN);
  - the layer-normed transformer's final norm carries no selection information.
  - The claim needs a scale-free definition of representation cost before it can be retested.
- **Dose-response HELD** (Spike 238, P368): label smoothing freezes β at a level that increases as ε → 0 (1.99, 2.45, 2.86; unsmoothed 3.65).
  - Exploratory: β ≈ 1.20 + 0.99·ln m, with m the loss-optimal margin. Candidate law: **β = β₀ + ln(attained margin)**. With the logistic margin growing like log τ, this predicts β ~ log log τ, which is P356's sub-logarithmic, saturating-looking rise.
- **Margin → β, prospective: NEITHER** (Spike 239, P369). The smoothing-calibrated law predicts logistic β from the measured mean margin within 3.3–5.7% (bar 5%). It underpredicts systematically (slope 1.25 vs 0.99). The margin carries most of β but not all.
- **Dense calibration** (Spike 240, P370): for GD, β = 1.15 + 1.07·ln m (R² 0.98) over seven smoothing levels; it retrodicts unsmoothed GD within 2%. Adam: β is 12–13% below the curve, so the ℓ₂ margin is not Adam's state variable.
- **Dictionary-dependence of the energy** (Spike 243, P371): pretraining installs atoms that make A-consistent completions cheap (88% vs 51%). Removing the first layer removes it. The energy is the representation cost *given the current parameters*, not a fixed property of the architecture: this is mechanism reuse.
- **Transformer energy, second attempt: BROKEN** (Spike 241, P373). Distance from init and time to fit are uninformative for transformers but track the MLP energy (ρ 0.80). The representation-cost claim is confirmed for MLPs and unconfirmed for transformers by three operationalisations.
- **Kernel costs for transformers** (Spike 244, P374): the init tangent kernel's RKHS cost is informative and architecture-specific, but below multiscale TV. A Hamming smoother ties TV. No leftover per-task structure is detectable. Working conclusion: transformers sit nearer the smoother/kernel end of the law, with low β, so their selection is flat rather than governed by an undiscovered cost.
- **Prediction 3 BROKEN at n = 4** (Spike 247, P376): a weight-tied looped transformer selects exactly like the untied one (Δ shift −0.003, agreement −0.014).
- **Mechanism reuse is graded** (Spike 246, P375): agreement with the donor falls 96 → 78% as the conflict grows from 1 to 6 seen cells (fresh 52%). The free-atom discount shrinks smoothly.
- **Edit cost predicts reuse** (Spike 248, P377). The energy of a completion for a pretrained net is the path norm of the *correction* to its existing output. With one parameter it beats the fitted descriptive law. This is the theory's 'cost of the change' made quantitative.
- **The margin is not the universal state variable** (Spike 249, P378). With fixed norms and a fixed output scale, β still rises with time and falls as the scale grows. The margin law holds for unnormalised GD and smoothing only. Revised reading: β tracks the flow's directional (angular) convergence, and the output scale acts as laziness. For unnormalised nets the margin is a proxy for both.
- **Shared unit slope** (Spike 250, P379). GD: β = 1.15 + 1.07·ln m. Adam: β = 0.54 + 1.12·ln m. So P(f) ∝ e^(−a·PN)·m^(−PN), with an optimiser-specific a.
- **Transformers are flat, not hidden** (Spike 251, P380). With 30 seeds the per-task ceiling is only 0.07 above the smoothness law.
- **Directional convergence BROKEN as the state variable** (Spike 252, P381): ρ(β, log θ) = −0.15 across regimes. The most converged arm has the lowest β. β depends on the regime (laziness) and on time jointly; a single scalar has not been found.
- **Transformer readout scale is not a lever** (Spike 253, P382).
- **The edit cost does not transfer to real-data donor choice** (Spike 254, P383).
