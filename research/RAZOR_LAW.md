# The razor law: Occam's razor as a mismatch of two norms

*2026-12-28. Leap note building on Theorem 17 (`research/NETWORK_CODIMENSION.md`). Status: paper proof sketch for one needed unit.*

*Tests: the p = 2 law HELD ×5 (Spike 339, P522). Depth as a tail exponent HELD ×3 and BROKEN ×1, the depth-4 constant converging slowly (Spike 340, P525). Real data HELD ×3 (Spike 341, P523). Gradient descent HELD ×3, including the dense null (Spike 342, P524).*

## The claim in one line

For a scale-invariant unit, the prior cost of u irrelevant inputs is set by two exponents and nothing else:
- **p**, the exponent of the *slack body*, which is decided by what "computing f" means;
- **β**, the tail exponent of the *prior body*, i.e. the prior's level sets.

  **−log P_u ≍ (1/p − 1/β)·u log u if β > p; ≍ u if β = p; ≍ u^{β/p} if β < p; ≍ log u for polynomial tails.**

The description-length razor (cost ∝ u, one "code length" per irrelevant input) is not a universal law in this picture. It is the critical line β = p of a phase diagram:
- β > p is a super-MDL (factorial) phase, where the prior over-penalises irrelevant inputs;
- β < p is a sub-MDL (stretched) phase, where irrelevant inputs become nearly free.

## Where the two exponents come from

**The slack exponent p.** A unit computes f despite inert weights v iff their contribution stays inside its margin.
- *Exact correctness* (every Boolean inert pattern y): the worst case of v·y is Σv⁺ or −Σv⁻, so the slack body is an ℓ¹ ball, p = 1. This is Theorem 17's setting. The box reduction is checked in `proofs/lean/BoxReduction.lean`.
- *Probable correctness* (random ±1 or Gaussian inert inputs, error probability ≤ δ on each relevant input): by the central limit theorem v·y ≈ N(0, ‖v‖₂²), so the constraint is z_δ‖v‖₂ ≤ margin and the slack body is an ℓ² ball, p = 2.
- *One irrelevant input at a time* (one-hot inert inputs): each |v_i| ≤ margin separately, so the slack body is an ℓ^∞ ball, p = ∞. The razor is then exponential for every prior, which is the trivial row.

**The prior exponent β.** For i.i.d. weights with log density −c|x|^β(1 + o(1)), β is the tail exponent. Bounded support is β = ∞.

## Theorem 18 (two-exponent law; paper sketch, one needed unit)

**Setting.**
- One threshold unit with active parameters θ ∈ ℝ^{m+1}, i.i.d. with tail exponent β.
- Inert weights v ∈ ℝ^u, i.i.d. with a bounded density positive at 0 and E|v|^p < ∞.
- Acceptance condition: ‖v‖_p ≤ M(θ), with M positively homogeneous of degree 1. For p = 1, Theorem 17's two one-sided budgets are equivalent up to e^{O(u)}.

**Claim.**
1. β = ∞: −log P_u = (1/p)·u log u + O(u).
2. p < β < ∞: −log P_u = (1/p − 1/β)·u log u + O(u).
3. β = p: −log P_u = Θ(u).
4. 0 < β < p: −log P_u = Θ(u^{β/p}).
5. Polynomial tails: −log P_u = Θ(log u).

**Sketch.** As in Theorem 17, with the ℓ^p small ball in place of the ℓ¹ one.
- vol(B_p^u(A)) = (2Γ(1 + 1/p)A)^u/Γ(1 + u/p). So P(‖v‖_p ≤ A) = e^{O(u)}·A^u/Γ(1 + u/p) for A = o(u^{1/p}), and P(‖v‖_p ≤ A) ≥ ½ for A ≥ K u^{1/p} (law of large numbers for Σ|v_i|^p).
- Trading the scale s of θ: maximise −c s^β + u log s − (u/p) log u.
  - If β > p, the optimum s^β ≍ u lies below u^{1/p} and gains (u/β) log u.
  - If β ≤ p, the scale goes to K u^{1/p}, which costs Θ(u^{β/p}).
- Upper bounds split at s = ε u^{1/p}. Below it the small ball is ≤ (Cε)^u; above it the tail is ≤ e^{−c(εu^{1/p})^β}.

**Checks against what is known here.** p = 1 is Theorem 17, confirmed in every regime (P518, P521). In particular, Spike 336's Cauchy result, an extra 3 ln 2 per doubling, is the polynomial-tail row with s ≍ u.

## Proposition 19 (depth is a tail exponent)

If every weight is a product of L independent factors with tail exponent β and constant c, the product has tail exponent β/L and constant Lc. Spreading the size equally over the factors is optimal: log P(|X₁⋯X_L| > x) = −Lc·x^{β/L}(1 + o(1)).

For Gaussian factors (β = 2, c = ½), the effective tail is exp(−(L/2)|x|^{2/L}). Combined with Theorem 18:

| depth L | exact correctness (p = 1) | probable correctness (p = 2) |
|---|---|---|
| 1 | ½·u log u | Θ(u) (MDL line) |
| 2 | Θ(u) (MDL line) | Θ(u^{1/2}) |
| 3 | Θ(u^{2/3}) | Θ(u^{1/3}) |
| L | Θ(u^{2/L}) | Θ(u^{1/L}) |

So, for exact correctness, depth 2 under Gaussian priors lands exactly on the MDL line (the Bayesian counterpart of "ℓ² on two factors is ℓ¹ on their product", Hoff, arXiv:1611.00040). Depth ≥ 3 is sub-MDL. A depth-L diagonal factorisation should match a single-layer prior with density ∝ exp(−(L/2)|x|^{2/L}) to leading order.

The inert weights are products too, and their density at 0 diverges like (log 1/|x|)^{L−1}. In the β ≤ p phases the optimum sits where the inert constraint holds with constant probability, so that divergence does not change the leading order. It only adds mass near zero.

## Proposition 20 (independence, not tails, makes sparsity)

Only the direction θ/‖θ‖ matters for a scale-invariant unit. So:
1. If the prior density is a function of a gauge ‖θ‖_K, then P_u(f) = vol(C_f ∩ K)/vol(K) exactly. The prior acts only through the shape K of its level sets.
2. For i.i.d. generalised-normal(β) weights, K is the ℓ^β ball. The razor exponent 1/p − 1/β is the difference of the volume exponents of the slack ball (ℓ^p) and the prior ball (ℓ^β): vol B_q^n ≈ n^{−n/q}.
3. Every rotation-invariant prior (multivariate Student, any radial law) gives exactly the Gaussian P_u, whatever its tail.

Heavy tails make irrelevant inputs cheap only together with coordinate independence. That combination puts the angular mass on the axes; this is asymptotic independence in extreme-value theory.

*Prior art for 1–2.* For i.i.d. weights with density ∝ e^{−|t|^p}, the joint density depends only on ‖θ‖_p. So the measure of a cone is its share of the ℓ^p ball: a one-line fact. Barthe, Guédon, Mendelson & Naor (arXiv:math/0503650) "propose realizations in terms of independent random variables" of distributions on B_p^n. We read their abstract only.

## Proposition 21 (depth sparsifies only along a privileged basis; exact)

Take a dense linear layer W ∈ ℝ^{n×d} with i.i.d. N(0,1) entries, followed by anything: further dense layers, or an output vector a. The first-layer input weights enter only through W, and W has the same law as W·R for every rotation R of the input space.
- For a linear readout, θ = Wᵀa is, given a, distributed as N(0, ‖a‖²I). Its direction is uniform on the sphere, exactly as for one Gaussian perceptron.
- So a dense deep *linear* threshold classifier with Gaussian layers has exactly the depth-1 Gaussian prior over functions, at every depth and width. There is no depth razor at all.
- For a dense threshold first layer, each first-layer unit is a Gaussian perceptron, so by Corollary 17a each needed unit pays the depth-1 Gaussian razor (½ per needed unit at p = 1), whatever follows downstream.

Depth turns into a heavier tail, and so into a weaker razor and an input-sparse prior over functions, only when the multiplicative structure is tied to the input coordinates: diagonal or elementwise factorisations, sparse connectivity, axis-aligned gating.

This is the volume-side counterpart of a known gradient-descent result. On fully connected linear networks, gradient descent "converges to the hard margin linear support vector machine solution, regardless of depth". On linear convolutional networks it converges to a predictor "related to the ℓ_{2/L} bridge penalty in the frequency domain" (Gunasekar, Lee, Soudry & Srebro, arXiv:1806.00468). Prior volume (Propositions 19–21) and implicit bias agree on where depth makes a network sparse.

## Theorem 18′ (the dual-norm reading of p)

Suppose the irrelevant inputs range over a symmetric convex set Y and the unit must be correct for every y ∈ Y. Then the inert contribution's worst case is sup_{y∈Y} v·y = ‖v‖_{Y°}, the dual (polar) norm, so the slack body is the polar body Y°.
- For Y the unit ball of ℓ^q, the slack is ℓ^p with p = q/(q − 1).
- The Boolean cube {0,1}^u, a translate of the ℓ^∞ ball, gives ℓ¹; the translation only shifts the threshold, which is Theorem 17's two one-sided budgets.
- ℓ² inputs give ℓ²: Spike 339's computation is the exact worst case over the Euclidean ball, as well as the CLT form of probable correctness.
- One-hot inputs (the ℓ¹ ball) give ℓ^∞.

**The razor law in one sentence:** the cost of irrelevant inputs is the volume mismatch between the polar of the set the irrelevant inputs live in and the level set of the prior, with exponent 1/p − 1/β.

## Theorem 22 (exact two-unit factorisation for XOR; real weights)

Theorem 12's no-compensation argument uses only threshold logic. With real weights, therefore, a [2,1] network computes XOR on every inert slice iff its output gate g is an AND/OR of literals and each hidden unit keeps the matching 2-input table on every slice. Hence

  P_net(u) = Σ_g P(g) · Σ_{(T1,T2): g(T1,T2) = XOR} P_T1(u)·P_T2(u),

exactly, for any prior that is i.i.d. across units.

By Theorem 17 applied to each table, −log P_net(u) = 2(1 − 1/β)·u log u + O(u) for β > 1, and correspondingly in the other regimes (twice the one-unit rate, from the dominant pair). This proves Conjecture 17b for XOR, the first w* = 2 case.

Checks: the formula matches a full-network Monte Carlo at u = 0–3 (Spike 344's pre-registration check, |z| ≤ 1.9). The XOR coefficients measured in Spike 344 (P528) are 1.9986, 1.4968, 0.9817 and 0.000, against 2, 1.5, 1 and 0.

## Practical corollary (Spike 345)

One elementwise gate s ⊙ x in front of a ReLU MLP is a depth-2 diagonal factorisation of every input column. Two gates are depth 3. Dense hidden layers are rotation invariant in the input space. So the razor law predicts, for training with weight decay:
- gates cut the weight on irrelevant inputs and improve accuracy;
- extra dense layers do not.

## What would refute it

- Spike 339 (p = 2, probable correctness): the coefficients ½, ¼ and 0 for uniform, β = 4 and Gaussian priors; Θ(u^{1/2}) for Laplace; Θ(log u) for Cauchy.
- Spike 340 (depth): depth 2 on the MDL line, with the same linear rate as a Laplace prior; depth 3 and 4 stretched, matching exp(−(L/2)|x|^{2/L}) priors.
- Spike 341 (real data): deeper diagonal factorisations put less weight on noise features and generalise better with many of them.
- Spike 342 (training front): gradient descent on the same data shows the diagonal depth effect and no depth effect for dense layers.
