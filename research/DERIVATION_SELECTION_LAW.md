# Toward deriving the selection law from the training dynamics (E2)

**Status:** derivation programme (2026-12-10). Step 3's width form was refuted by Spike 215. Some steps are exact, two are imported theorems (with their scope stated), and one is open, stated as a conjecture with a testable consequence. Target law: `research/UNIFIED_THEORY.md`, P(f) ∝ exp(−β·C(f) − κ·K(f)), supported by P340, P341 and P344.

## Step 0: the only randomness is the initialisation (exact)

The nets of Spikes 139, 185, 210 and 214 train full-batch and deterministically. So the trained completion is a deterministic function of the initial weights, f = Φ(θ₀), and

  P(f) = μ₀(Φ⁻¹(f)) = Σ_d μ₀(Basin(d)), summed over the descriptions d that realise f,

where μ₀ is the Gaussian initial measure and Basin(d) is the set of initialisations that end in description d. **The selection law is a statement about the Gaussian volumes of basins of attraction.** The "volume term" of the unified law is literally μ₀(Basin(d)). Spike 209 (P339) ruled out the remaining deterministic optimiser factors, so this is where the finite-β part of the law must come from.

## Step 1: the lazy end, and why the kernel term is exactly a Gibbs term in Hamming distance (exact under one assumption)

In the lazy limit (α → ∞, P269), Φ(θ₀) is the sign of the minimum-norm interpolant of the *random-feature* tangent kernel K_{θ₀}. At infinite width this concentrates on the deterministic kernel completion f_K. At finite width, each held-out bit flips relative to f_K with some probability p.

- **Assumption.** The flips at the h held-out inputs are independent, with a common p.
- **Consequence.** P(f) = p^{K(f)}·(1 − p)^{h − K(f)} ∝ exp(−κ·K(f)), with κ = log((1 − p)/p).

So the kernel term of the law is *exactly* the independent-flip model, and κ is the log-odds of per-bit agreement with the kernel. This is checkable from the existing data: P344's κ ≈ 1.5 at α = 30 implies p ≈ 0.18.

## Step 2: the rich end, and why the cost is a path norm (imported theorems)

- **P291 (Lean).** The reduced flow is exactly steepest descent in the block norm max_j ‖Δw_j‖/‖w_j⁰‖, whose dual is the ℓ₁-over-units norm.
- **Gunasekar, Lee, Soudry & Srebro (2018).** For linear predictors on separable data under logistic loss, steepest descent in a norm converges in direction to the maximum-margin separator in that norm.
- **Chizat & Bach (2020).** Wide two-layer homogeneous (ReLU) networks trained by gradient flow on logistic loss converge to a maximum-margin classifier in the variation norm (F₁). The F₁ norm is the infinite-width ℓ₁ path norm.
- **P296 (Lean).** On the rescaling orbit, the minimal ℓ₂ weight cost equals the ℓ₁ path norm.

Together these make the β → ∞ end of the law a theorem in the infinite-width homogeneous case: the completion maximises the F₁ margin, i.e. it minimises the path norm at fixed margin. Two scope limits remain:
- our nets use tanh with bias, which is not homogeneous;
- the circuit cost C is a discrete proxy for the path norm (they correlate at 0.58–0.61, P293/P295).

## Step 3: the open step (finite width, finite time)

**Conjecture (basin-volume form).** The rich-regime basin of a description d with C(d) hyperplanes has initial measure

  μ₀(Basin(d)) ≈ Ω(d) · ρ^{C(d)},

where ρ is the probability that a random initial unit lies in the catchment of a required hyperplane, and Ω(d) counts symmetric copies. This gives β = −log ρ, and the Gibbs form follows.

**Why it is plausible.**
- Units move by their own local residual correlation (the flow), so each required hyperplane must be recruited by a unit that starts near enough to it.
- With roughly independent units, the joint probability factorises.
- This matches P246 (staged, modestly greedy unit discovery) and the THEORY §3.8 form Ω^γ·exp(…).

**A testable consequence not yet run.** ρ grows with width M, because more units give more chances to land in each catchment. So **β should fall as width grows**, with the rich regime held fixed. More precisely:
- 1 − ρ(M) ≈ (1 − q)^{M/C} for a per-unit catchment probability q;
- so β(M) = −log(1 − (1 − q)^{M/C}) should fall roughly geometrically in M.

This is the next pre-registrable test of the derivation (n = 4, widths 4–64, exact costs).

**What a proof needs.** A large-deviation estimate for the basins of a mean-field two-layer flow at finite width. That is, P(the trained net uses description d) as an explicit functional of the initial Gaussian measure. No such result is known for tanh networks, which makes this the mathematical gap behind E2.

## Summary

| Piece of the law | Status |
|---|---|
| Randomness = initial measure; volume term = basin measure | Exact (full-batch training) |
| κ·K term = independent flips around the kernel completion | Exact under the independence assumption |
| β → ∞ end = max F₁ margin = min path norm | Theorem in the wide homogeneous case (Chizat–Bach; Gunasekar et al.); P291 and P296 in Lean for our flow |
| Finite β = −log(per-unit recruitment probability) | **Refuted** (Spike 215, P345): β is nearly width-independent (1.70 → 1.84 over widths 4–64) |
| κ = logit of per-bit agreement with the kernel | An identity of the Hamming-Gibbs form (H215.3), not an assumption. κ rises with width (0.72 → 1.41), as kernel concentration predicts |

**After Spike 215.** β behaves like a property of the descent geometry rather than of unit counts. The block-norm steepest descent (P291) and the F₁ margin are both width-invariant. The next candidate: β is set by the *margin gap* between the best descriptions at successive cost levels, which a width-invariant max-margin argument would make an exponent. Test: β should correlate with the measured margin gap across tasks.


## After Spike 222 (P352): the init-measure route is refuted too

The candidate was log P(f) ≈ −min‖w‖²/(2a²) = −PN(f)/a², so β ∝ a⁻². The measured slope of log β against log a is −0.41, not −2. Where β does fall, laziness rises with it (the kernel gain goes from 0.02 to 0.19).

Two derivations of the sharpness have now failed: unit recruitment (P345) and the initial measure (P352). What survives is empirical but robust: β ≈ 3.3 in the rich regime across optimiser, width and activation (P351), prospective across n (P348). β falls as training turns lazy, and the kernel term rises.

Next candidate: **the margin gap.** If training maximises the normalised margin and seeds differ by small perturbations, P(f) should fall off with the margin deficit between f and the best completion. Then β is the inverse spread of seed-to-seed margin noise, which is measurable directly.


## After Spike 223 (P353): the margin route is refuted; the law is a description length

Selection is log-linear in PN (best or near-best in 14 of 16 sets). The margin form 1/PN loses everywhere in the rich regime. The law is therefore P(f) ∝ exp(−β·PN(f)), with β ≈ 3.3 nats per unit of ℓ₁ path norm at margin 1: a **code length**.

Open question: why that rate? It is constant across optimiser, width and activation, and moves only when training turns lazy.
