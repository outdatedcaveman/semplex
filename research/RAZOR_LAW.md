# The razor law: Occam's razor as a mismatch of two norms

*2026-12-28. Leap note building on Theorem 17 (`research/NETWORK_CODIMENSION.md`). Status: paper proof sketch for one needed unit.*

*Tests: the p = 2 law HELD ×5 (Spike 339, P522). Depth as a tail exponent HELD ×3 and BROKEN ×1, the depth-4 constant converging slowly (Spike 340, P525); at u up to 2^20 the depth-3 and depth-4 constants and the p = 4 Laplace exponent all converge (Spike 346, HELD ×5, P530). Real data HELD ×3 (Spike 341, P523). Gradient descent HELD ×3, including the dense null (Spike 342, P524).*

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

## Proof of Theorem 18 (one needed unit, general p and β)

**Setting and assumptions.**
- Active parameters θ ∈ ℝ^d (d = m + 1), i.i.d. with density p_a. Inert weights v ∈ ℝ^u, i.i.d. with a symmetric density p_v.
- The unit is accepted iff θ ∈ C_f (an open cone) and ‖v‖_p ≤ M(θ). Here M is continuous and positively 1-homogeneous on C_f, with 0 < M(θ) ≤ L‖θ‖.
- (V) p_v ≤ B_v, p_v is continuous at 0 with p_v(0) > 0, and E|v|^p < ∞.
- (A∞) p_a has bounded support and is bounded below on a neighbourhood of some θ₀ ∈ C_f.
- (Aβ) log p_a(x) = −c|x|^β(1 + o(1)) as |x| → ∞, and p_a is bounded.
- (Apoly) c₁|x|^{−1−α} ≤ p_a(x) ≤ c₂|x|^{−1−α} for |x| ≥ 1.

Write G_u(A) = P(‖v‖_p ≤ A) and V_p = 2Γ(1 + 1/p).

**Lemma 1 (small ball).**
- Upper bound, for all A: G_u(A) ≤ (B_v V_p A)^u / Γ(1 + u/p).
- Lower bound: if A·u^{−1/p}·(log u)^{1/p} → 0, then G_u(A) ≥ ((p_v(0) − ε) V_p A)^u / Γ(1 + u/p) · (1 − o(1)) for every ε > 0.

*Proof.*
- vol B_p^u(A) = (V_p A)^u/Γ(1 + u/p), and the density of v is at most B_v^u.
- For the lower bound, write a uniform point of B_p^u(A) as A·U^{1/u}·g/‖g‖_p, with g_i i.i.d. ∝ e^{−|t|^p} and U uniform. (The density of g depends on ‖g‖_p only, so g/‖g‖_p is independent of ‖g‖_p.)
- Then max_i|g_i| ≤ (2 log u)^{1/p} and ‖g‖_p ≥ (u/(2p))^{1/p} with probability 1 − o(1).
- So all coordinates are at most A(4p log u/u)^{1/p} → 0, which lies in [−δ, δ], where p_v ≥ p_v(0) − ε. ∎

**Lemma 2 (law of large numbers).** G_u(A) ≥ 1 − u·E|v|^p/A^p, which is ≥ ½ once A ≥ (2uE|v|^p)^{1/p} (Markov's inequality on Σ|v_i|^p).

**Lemma 3 (Gamma growth).** log Γ(1 + u/p) = (u/p) log u − (u/p)(1 + log p) + O(log u).

**Proof of the five cases.**
- Write θ = sω with ω ∈ S^{d−1}. Then P_u = ∫_{C_f ∩ S^{d−1}} dω ∫₀^∞ s^{d−1} p_a^{⊗d}(sω) G_u(s M(ω)) ds.
- Fix a compact set K ⊂ C_f ∩ S^{d−1} of positive measure with M ≥ κ > 0 on K. Lower bounds restrict to ω ∈ K. Upper bounds use M(ω) ≤ L.

1. *(A∞), bounded support.*
   - Upper: s ≤ S, so P_u ≤ (B_v V_p L S)^u/Γ(1 + u/p), and Lemma 3 gives −log P_u ≥ (u/p) log u − O(u).
   - Lower: restrict to the neighbourhood of θ₀ where p_a ≥ ρ; there M ≥ κ. Lemma 1 with A = κ fixed gives −log P_u ≤ (u/p) log u + O(u).
2. *(Aβ), β > p.*
   - Upper: P(‖θ‖ > s) ≤ e^{−c's^β}. By Lemma 1, P_u ≤ E[min(1, (Cs)^u/Γ(1+u/p))] ≤ Σ_k e^{−c'(k−1)^β}(Ck)^u/Γ(1+u/p) + e^{−u}.
   - The sum is dominated by k^β ≍ u/β, which gives log P_u ≤ (u/β) log u − (u/p) log u + O(u).
   - Lower: restrict to ω ∈ K and s ∈ [r, 2r] with r = (u/(βc‖ω‖_β^β))^{1/β}. The shell has prior mass e^{−O(u)}·r^{O(1)}.
   - Since β > p, r = o(u^{1/p}/(log u)^{1/p}), so Lemma 1 applies with A = κr: log G_u ≥ u log r − (u/p) log u − O(u) = (u/β − u/p) log u − O(u).
3. *(Aβ), β = p, and 4. β < p.*
   - Upper: split at s₀ = εu^{1/p}.
     - Below s₀, Lemma 1 and Lemma 3 give G_u ≤ (C ε (pe)^{1/p})^u ≤ e^{−u} for small ε.
     - Above s₀, P(‖θ‖ > s₀) ≤ e^{−c'ε^β u^{β/p}}.
     - So −log P_u ≥ min(u, c''u^{β/p}).
   - Lower: restrict to ω ∈ K and s ∈ [Ku^{1/p}, 2Ku^{1/p}] with K ≥ (2E|v|^p)^{1/p}/κ. Lemma 2 gives G_u ≥ ½, and the shell has prior mass ≥ e^{−C u^{β/p}}.
   - So −log P_u = Θ(u^{β/p}); this is Θ(u) when β = p.
5. *(Apoly).*
   - Upper: as in 3–4, P_u ≤ e^{−u} + P(‖θ‖ > εu^{1/p}) ≤ e^{−u} + C(εu^{1/p})^{−α}.
   - Lower: the same shell has prior mass ≥ c·(u^{1/p})^{−dα}, because each of the d coordinates is large with polynomial probability.
   - So (α/p) log u − O(1) ≤ −log P_u ≤ (dα/p) log u + O(1). ∎

*Constants.*
- In case 2 the O(u) term involves c, β, p, p_v(0), κ and the geometry of C_f.
- In case 5 the constant is (number of coordinates that must be large together)·α/p. For AND that is 3α/p: 3 ln 2 per doubling of u at p = 1, (3/2) ln 2 at p = 2, and ln 2 and (3/4) ln 2 at p = 3 and 4 when α = 1. Spikes 336, 339 and 343 measured 2.13, 1.054, 0.699 and 0.521, against 2.08, 1.040, 0.693 and 0.520.

## Theorem 23 (several needed units, compensation included)

**Setting.**
- A [w, 1] threshold network with w = w*(f): every unit is needed, so no network with fewer non-constant units computes f.
- Hidden units are i.i.d. across units: active parameters θ_j as in Theorem 18, inert weight rows v_j ∈ ℝ^u. Output parameters come from any prior, independent of the hidden units.
- The irrelevant inputs range over a symmetric convex set Y (Theorem 18′).

**Claim.** −log P_u(f) = w*·R_{p,β}(u)·(1 + o(1)) in the light-tail case 2, i.e. w*(1/p − 1/β)·u log u + O(u). In the other cases it is Θ of the one-unit rate, R_{p,β}(u) being the one-unit rate of Theorem 18. Masked flips, i.e. non-box slack regions, change only the O(u) term (respectively the constant).

*Proof.*
- By the real-weight form of Theorem 15, the network computes f on every slice iff the shift vector S(y) = (v₁·y, …, v_w·y) lies in A(c) for every y ∈ Y. Here A(c) is the slack region of the relevant configuration c.
- *Outer box.* If |S_j| > ‖θ_j‖₁, unit j is constant on the relevant inputs, and the network would compute f with w − 1 non-constant units, contradicting w = w*. Hence A(c) ⊂ Π_j [−‖θ_j‖₁, ‖θ_j‖₁], and the event implies ‖v_j‖_{Y°} ≤ ‖θ_j‖₁ for every j.
- *Inner box.* If every unit keeps its table, the output is unchanged. So Π_j (−m_j(θ_j), m_j(θ_j)) ⊂ A(c), where m_j is unit j's margin, and ‖v_j‖_{Y°} < m_j for all j implies the event.
- Both sandwich events are products over units of one-unit events with 1-homogeneous acceptance functions (‖θ_j‖₁ and m_j). The units are independent. Theorem 18 applies to each factor, and both factors have the same leading rate. The output gate and the configuration contribute a u-independent positive factor. ∎

*Remark.*
- On integer grids the shape of A(c) matters at leading order: the parallelogram slack regions of the weight-2 tasks raise the polynomial degree, which is the gauge capacity (Proposition 16).
- In the continuum the shape only enters the e^{O(u)} factor. Compensation is a finite-resolution phenomenon of the razor, not a continuum one.

*Open (Conjecture 23b).* Width w > w*, with free units. The lower bound is immediate: free units can carry any inert weight. The upper bound needs a freezing lemma for unbounded weights, showing that every network computing f has at least w* units with bounded relative inert mass. Theorem 7's zonotope lemma uses a bound on the entries.

## Theorem 24 (grid–continuum bridge for the ℓ¹ slack body; exact, all u and M)

Let L_u(M) = #{v ∈ ℤ^u : ‖v‖₁ ≤ M}. This counts the integer inert-weight vectors that a one-unit AND with integer margin M tolerates under exact correctness (the cube case of Theorem 18′). Then, for all integers u ≥ 1 and M ≥ 0,

  (2M+1)^u / u!  ≤  L_u(M)  ≤  (2M+1)^u / u! · exp( u(u−1)(2u−1) / (6(2M+1)²) ).

The lower end (2M+1)^u/u! is exactly vol B₁^u(M + ½), the volume of the ℓ¹ ball of radius M + ½. So **the grid count is the continuum volume at the half-integer-shifted margin**, up to a factor between 1 and exp(u³/(3(2M+1)²)).

*Prior art (knowledge audit, 2026-12-30; `research/KNOWLEDGE_AUDIT_2026-12-30.md`).* L_u(M) is the Ehrhart polynomial of the cross polytope. That its zeros lie on Re M = −½ (step 2 below) is a known theorem: Kirschenhofer–Pethö–Tichy 1999 (via Meixner polynomials) and Bump–Choi–Kurlberg–Vaaler 2000, restated with an interlacing proof in Higashitani–Kummer–Michałek 2017, Example 3.3. Step 2 is a rediscovery. What is new here is the use: the identification of L_u(M) with the inert-weight slack count, and the explicit two-sided bound with the second-moment exponent (steps 3–4) and the u ~ M^{2/3} crossover.

*Proof.*
1. **Hypergeometric form.** Write L_u(M) = Σ_k 2^k C(u,k) C(M,k) = ₂F₁(−u, −M; 1; 2): split v by its support size k and the signs on the support, then count the compositions of at most M.
2. **Zeros on the line Re M = −½.**
   - The Meixner–Pollaczek polynomials are P_n^{(λ)}(x; φ) = (2λ)_n/n! · e^{inφ} · ₂F₁(−n, λ + ix; 2λ; 1 − e^{−2iφ}).
   - At λ = ½ and φ = π/2 this gives L_u(−½ − ix) = i^{−u} P_u^{(1/2)}(x; π/2).
   - For λ > 0 and 0 < φ < π these polynomials are orthogonal on ℝ with the positive weight |Γ(λ + ix)|² e^{(2φ−π)x} (DLMF 18.19.8 for the weight and orthogonality on ℝ; DLMF 18.20.10 for the ₂F₁ form). Hence their zeros x_j are real and simple.
   - So in z = M + ½ the polynomial L_u has the form (2^u/u!)·∏_j (z − i y_j), with real y_j = −x_j that come in ± pairs, since L_u is real.
3. **Bounds.** Because the y_j come in ± pairs, L_u(M) = (2^u/u!)·∏_j |z − iy_j| = (2^u/u!)·∏_j √(z² + y_j²).
   - Each factor is ≥ z, which gives the lower bound.
   - √(1 + t) ≤ e^{t/2} gives L_u ≤ (2^u/u!)·z^u·exp(Σ y_j²/(2z²)).
4. **The second moment.** Σ y_j² = u(u−1)(2u−1)/12.
   - The z^{u−2} coefficient of the monic form is e₂(iy) = ½·Σ y_j², since Σ y_j = 0.
   - Expanding the k = u, u−1, u−2 terms with Stirling numbers s(u, u−1) = −C(u,2) and s(u, u−2) = (3u−1)C(u,3)/4 gives the coefficient −u(u−1)/8 + a₂ with a₂ = (3u−1)C(u,3)/4 − (u²/2)·C(u−1,2) + C(u,2)²/2. This simplifies to u(u−1)(2u−1)/24.
   - With 2z² = (2M+1)²/2, this gives the stated exponent. ∎

*Checks* (`research/checks/theorem24_check.py`):
- the coefficient identity holds symbolically for general u;
- the Meixner–Pollaczek identity holds to 10⁻²⁵ at sample points;
- both bounds hold with exact integers for u ≤ 60 and M ∈ {0…39, 64, 128, 256, 1000, 4096}, with no violation;
- for M ≥ u, the log excess is 0.85–1.00 of the upper bound, so the bound is tight to a constant;
- the zeros lie on Re M = −½ to 10⁻⁵⁸ for u = 10, 16 and 24.

*What it settles.*
- **Where grid and continuum agree, and where they do not.** The grid reproduces the continuum (uniform-prior) razor to first order iff u³ ≪ M², that is u ≪ W^{2/3} at weight scale W ~ M. For fixed M and u → ∞, L_u(M) is a polynomial in u of degree M, because C(M,k) = 0 for k > M. That is the grid regime of Theorems 12 and 15, with degree W − 1. The continuum factorial razor u log u is the opposite limit.
- So the two families of results describe the two orders of the limits (u, W) → ∞. The crossover scale is u ~ W^{2/3}. It is not u ~ W, which is what proposal (b) guessed.
- The half-integer shift M → M + ½ is the exact first-order correction. It equals the boundary term of a lattice-point count.
- *Not covered.* The box slack bodies of Theorem 15 (pos v ≤ p, neg v ≤ n) and multi-unit cells (Spike 314) are not covered. Their counts are sums of products of the same kind; whether their Ehrhart zeros are also confined to a line is open.
- *Status of proposal (b).* Done for the ℓ¹ body, by a different route from the one proposed: orthogonal polynomials instead of Barroero–Widmer. The o-minimal counting gives only O(W^{d−1}) error terms with dimension-dependent constants, which cannot see the u³/M² crossover.

## Theorem 24b (symmetric box slack body; exact) and Conjecture 24c (asymmetric boxes)

Let C_{p,n}(u) = #{v ∈ ℤ^u : Σv⁺ ≤ p, Σv⁻ ≤ n}. These are the per-unit counts of Theorem 15. Their continuum counterpart is V(P, N) = vol{v ∈ ℝ^u : Σv⁺ ≤ P, Σv⁻ ≤ N} = (1/u!)·Σ_k C(u,k)²·P^k·N^{u−k}.

**Theorem 24b.** For all integers u ≥ 1 and M ≥ 0,

  V(M+½, M+½) ≤ C_{M,M}(u) ≤ V(M+½, M+½) · exp( u(u−1)(u²−u+1) / (6(2u−1)(2M+1)²) ).

As u → ∞ the exponent is ≈ u³/(48M²). That is a quarter of the ℓ¹ constant, with the same crossover u ~ M^{2/3}.

*Prior art (knowledge audit, 2026-12-30).* {v : Σv⁺ ≤ 1, Σv⁻ ≤ 1} = conv(±e_i, e_i − e_j) is unimodularly equivalent to the classical root polytope of type A (the symmetric edge polytope of the complete graph), so C_{M,M}(u) is its Ehrhart polynomial Σ_k C(u,k)² C(M+u−k, u) (Bacher–de la Harpe–Venkov 1997; agreement checked exactly for u ≤ 14, M ≤ 19). That its zeros lie on Re M = −½ (step 4 below) is Higashitani–Kummer–Michałek 2017, Example 3.5 (Selecta Math. 23). Step 4 is a rediscovery. What is new is the slack-body identification and the bound of steps 5–6.

*Proof.*
1. **Generating function.** Per coordinate, Σ_{p,n} X^p Y^n counts v_i by its positive or negative part. So Σ_{p,n} C_{p,n}(u) X^p Y^n = (1 + X/(1−X) + Y/(1−Y))^u / ((1−X)(1−Y)) = (1−XY)^u / ((1−X)(1−Y))^{u+1}.
2. **The diagonal.** The diagonal p = n = M gives C_{M,M}(u) = Σ_j (−1)^j C(u,j) C(M+u−j, u)². So Σ_M C_{M,M}(u) x^M = (1−x)^u·₂F₁(u+1, u+1; 1; x). By Euler's transformation this equals h(x)/(1−x)^{u+1}, with h(x) = Σ_k C(u,k)² x^k.
3. **The ₃F₂ form.** Σ_M x^M Σ_k C(u,k)C(u+k,k)C(M,k) = (1−x)^{−1}·₂F₁(−u, u+1; 1; −x/(1−x)). By Pfaff's transformation this is also h(x)/(1−x)^{u+1}. Hence C_{M,M}(u) = Σ_k C(u,k)C(u+k,k)C(M,k) = ₃F₂(−u, u+1, −M; 1, 1; 1).
4. **Zeros on the line Re M = −½.** By DLMF 18.20.9, with a = b = ½: C_{M,M}(u) at M = −½ − ix equals i^{−u}/u!·p_u(x; ½, ½, ½, ½), a continuous Hahn polynomial. These are orthogonal on ℝ with the positive weight |Γ(½ + ix)|⁴ (DLMF 18.19.3). So their zeros x_j are real and simple, and C_{M,M}(u) = lead·∏_j (z − iy_j) with z = M + ½ and the real y_j in ± pairs.
5. **The bounds.** Exactly as in Theorem 24: lead·z^u ≤ C_{M,M}(u) ≤ lead·z^u·exp(Σ y_j²/(2z²)), and lead·z^u = V(M+½, M+½).
6. **The second moment.** Expanding the k = u, u−1, u−2 terms with Stirling numbers gives Σ y_j² = u(u−1)(u²−u+1)/(12(2u−1)). The ratios used are a_{u−1}/a_u = u/2 and a_{u−2}/a_u = C(u,2)(u−1)/(2(2u−1)), where a_k = C(u,k)C(u+k,k). ∎

*Checks* (`research/checks/theorem24b_check.py`):
- both count identities hold exactly for u, M ≤ 30;
- the continuous Hahn identity holds to 10⁻³³;
- the second-moment formula holds symbolically for general u;
- the generating-function identity holds to order 40 for u ≤ 12.

Earlier numerical evidence (`research/checks/conj24b_check.py`):
- zeros on the line for u ≤ 16;
- a lower bound with no violation in 17,496 cells;
- an excess constant tending to 1/48.

**Conjecture 24c (asymmetric boxes; now Theorem 24c, below).** C_{p,n}(u) ≥ V(p + ½, n + ½) for all u, p, n.
- *Reformulation (audit, 2026-12-30).* {v : Σv⁺ ≤ p, Σv⁻ ≤ n} = pΔ + n(−Δ), the Minkowski sum of the dilated standard simplex Δ = conv(0, e_1, …, e_u) and its reflection (take a = v⁺, b = v⁻). So C_{p,n}(u) is the bivariate (mixed) Ehrhart polynomial of the pair (Δ, −Δ), and V(P, N) = Σ_k C(u,k)² P^k N^{u−k}/u! is its mixed-volume expansion. The literature to search before attacking 24c: mixed Ehrhart polynomials (McMullen), lattice points in Minkowski sums of simplices (Postnikov 2009, §11), and Minkowski sums of cross polytopes (arXiv:2608.16037). Not yet read.
- No violation in 17,496 exact cells, with p ≠ n included (`research/checks/conj24b_check.py`).
- For p ≠ n the count is a polynomial in two variables, and the one-variable zero argument does not apply.
- *Attempted 2026-12-30: induction on u through the last coordinate.* The recursion is C_{p,n}(u) = Σ_{t=0}^{p} C_{p−t,n}(u−1) + Σ_{t=1}^{n} C_{p,n−t}(u−1), against V(P,N;u) = ∫₀^P V(P−t,N;u−1)dt + ∫₀^N V(P,N−t;u−1)dt.
  - Monotonicity bounds each discrete sum below by an integral. The positive side covers [0, p+½], but the negative side covers only [0, n−½].
  - The shortfall, a strip of width 1 near N worth about V(P,N), is not covered by the midpoint excess of about ½·(V(P,N) − V(0,N)).
  - So the naive induction fails by a boundary term.
- *Checked 2026-12-30:* for fixed n, the zeros of p ↦ C_{p,n}(u) do **not** lie on a line. At u = 8 and n = 20 their real parts span −1012 to −1.09. So a proof needs another route, for example a termwise comparison or log-concavity in (p, n). The coefficient formula C_{p,n}(u) = Σ_j (−1)^j C(u,j)·C(p+u−j, u)·C(n+u−j, u), from the generating function, holds and is checked exactly for u, p, n ≤ 8.

## Theorem 24c (asymmetric box slack bodies; proved 2026-12-30, supersedes Conjecture 24c)

Write G_u(a, b) = C_{a−½, b−½}(u), so that V(P, N) is the top-degree part of G_u at (P, N). Let K_u(P, N) be its degree-(u−2) part.

**Theorem 24c.** For all integers u ≥ 1 and p, n ≥ 0, with P = p + ½ and N = n + ½,

  V(P, N) ≤ C_{p,n}(u) ≤ V(P, N) · exp( K_u(P, N) / V(P, N) ).

Here V and K satisfy
- u² V_u = (2u−1)(P+N) V_{u−1} − (P−N)² V_{u−2}, with V₀ = 1, V₁ = P + N;
- u² K_u = (2u−1)(P+N) K_{u−1} − (P−N)² K_{u−2} + (u−1)² V_{u−2}, with K₀ = K₁ = 0.

On the diagonal P = N, K_u/V_u equals Theorem 24b's exponent.

*Proof.*
1. **Recurrence.** u²·G_u = (2u−1)(a+b)·G_{u−1} + ((u−1)² − (a−b)²)·G_{u−2}, with G₀ = 1 and G₁ = a + b.
   - Multiplication by p and by n acts on the generating function Σ C_{p,n}(u) X^p Y^n = B^u/A^{u+1} (A = (1−X)(1−Y), B = 1 − XY) as θ_X = X∂_X and θ_Y = Y∂_Y.
   - Dividing by B^{u−2}/A^{u+1} turns the recurrence into a rational identity in (X, Y, u), verified symbolically.
   - On the diagonal it is the recurrence of Higashitani–Kummer–Michałek 2017, Example 3.5.
2. **Parity.** G_u(−a, −b) = (−1)^u G_u(a, b).
   - This follows from bivariate Popoviciu reciprocity, Σ_{p,n≥1} F(−p, −n) X^p Y^n = R(1/X, 1/Y) for polynomial F with generating function R.
   - Here R(1/X, 1/Y) = (−1)^u·XY·R(X, Y), so C_{−p−1, −n−1} = (−1)^u C_{p,n}. It also follows from the recurrence.
3. **Zeros on rays.** Fix a ray (a, b) = t(α, β) with α, β > 0, and put h_u(s) = i^{−u}·G_u(isα, isβ). By parity h_u is a real polynomial of degree u with leading coefficient V(α, β) > 0, and

     u²·h_u(s) = (2u−1)(α+β)·s·h_{u−1}(s) − ((u−1)² + (α−β)²s²)·h_{u−2}(s).

   The last coefficient is strictly positive for every real s when u ≥ 2. The interlacing induction of HKM17 (Lemma 2.5 there; Favard-type) therefore applies:
   - if h_{u−1} and h_{u−2} are real-rooted and strictly interlace, h_u takes alternating signs at the u−1 zeros of h_{u−1};
   - it has the right signs beyond the extreme zeros;
   - so h_u has u real simple zeros interlaced by those of h_{u−1}.
   The base case is h₀ = 1, h₁ = (α+β)s. Hence every zero of t ↦ G_u(tα, tβ) lies on Re t = 0.
4. **Bounds.** Since the coefficients are real and the zeros are ±iy_j (plus 0 when u is odd), G_u(tα, tβ) = V(α,β)·t^{u mod 2}·∏_j (t² + y_j²).
   - At t = 1 each factor is ≥ 1, which gives G_u(α, β) ≥ V(α, β).
   - 1 + y² ≤ e^{y²} gives G_u(α, β) ≤ V·exp(Σ_j y_j²), and Σ_j y_j² = K_u(α, β)/V(α, β) is the t^{u−2} coefficient over the leading one.
   - Take (α, β) = (p + ½, n + ½). ∎

*Checks* (`research/checks/theorem24c_check.py`):
- the recurrence holds symbolically in u (generating-function identity);
- the recurrence and parity hold for the exact polynomials, u ≤ 10;
- both bounds hold in exact rational arithmetic in all 28,830 cells u ≤ 30, p, n ≤ 30, with no violation;
- the ray zeros lie on Re t = 0 for sampled rays, u ≤ 24;
- the diagonal exponent equals Theorem 24b's.

*Prior-art search (AGENTS rule 9), 2026-12-30.* Mouseion full-text "Ehrhart polynomial roots Minkowski sum simplex negative simplex bivariate" returned Postnikov 2009 §6 and Stanley EC1 index entries, none on these roots. alphaXiv returned mixed Ehrhart polynomials and Minkowski sums of cross polytopes (arXiv:2608.16037; grepped, no root results). No result on the zeros of the bivariate count of pΔ + n(−Δ) was found.
- The method is HKM17's interlacing argument. The new step is a three-term coefficient that depends on s but stays positive.
- The diagonal case is HKM17's theorem.
- Novelty is claimed only for the two-parameter statement, as far as these searches reach.

*What it settles.* Conjecture 24c is proved. Every per-unit box count of Theorem 15 equals its continuum volume at the half-shifted margins, up to the factor exp(K/V). This holds for all u and asymmetric (p, n). The bound is weak when u ≫ min(P, N): K/V reaches 2141 at u = 30, p = 0, n = 30.

**Consequence for Spike 314.** The XOR cell counts are sums of products of C_{p,n}(u) with p + n = min(a) − 1. Terms with p = n are covered by Theorem 24b, and all terms by Theorem 24c.

**Corollary 24d (XOR cells; checked 2026-12-30).** Let Q_W(u) = 4·Σ_{a₁,a₂ ≤ W} Σ_{p+n = min(a₁,a₂)−1} C_{p,n}(u). This is √N_u for XOR in [2,1] networks: H314.4 holds on all six counted cells. Applying Theorem 24c termwise,

  4·Σ V(p+½, n+½; u) ≤ Q_W(u) ≤ 4·Σ V·exp(K/V).

So the continuum count, with every threshold slack shifted by ½, is a lower bound on the exact XOR count for all W and u.
- **Check** (`research/checks/corollary24d_xor_check.py`): no violation of either bound for W ∈ {1, 2, 3, 4, 8, 16, 32, 64} and u ∈ {0, 1, 2, 4, 8, 16}. The formula reproduces all six counted cells of Spike 314.
- **The ratio Q/lower bound goes to 1 when u³ ≪ W².** It is 1.0024 at W = 64, u = 4; 1.015 at W = 64, u = 8; and 2.5 at W = 2, u = 4. This is the u ~ W^{2/3} crossover of Theorem 24, now for a two-unit task.
- **Caveat.** The upper bound is weak once u ≫ min(p, n), because terms with p = 0 or n = 0 have large K/V.
- **Lean.** The recurrence identity behind Theorem 24c is proved symbolically for general u (sympy). A Lean check needs a built Mathlib, which this container lacks (the toolchain is v4.12.0, with no `.lake` cache), so it is deferred.


## What would refute it

- Spike 339 (p = 2, probable correctness): the coefficients ½, ¼ and 0 for uniform, β = 4 and Gaussian priors; Θ(u^{1/2}) for Laplace; Θ(log u) for Cauchy.
- Spike 340 (depth): depth 2 on the MDL line, with the same linear rate as a Laplace prior; depth 3 and 4 stretched, matching exp(−(L/2)|x|^{2/L}) priors.
- Spike 341 (real data): deeper diagonal factorisations put less weight on noise features and generalise better with many of them.
- Spike 342 (training front): gradient descent on the same data shows the diagonal depth effect and no depth effect for dense layers.

## Next round (from the 2026-12-30 references)

These are proposals, not yet pre-registered. Each one becomes a spike report with numeric criteria before any run.

- **(a) Loss as a razor knob.**
  - Train the same planted-feature tasks as Spikes 341–342 with cross-entropy and with a margin-capped loss: hinge with margin m, or Anselmi's RDZ.
  - Prediction from Theorem 18: capping the margin keeps weights at the scale where the slack region is narrow. The capped loss should then put less total weight on the u irrelevant inputs at equal training accuracy.
  - Broken if the capped loss gives ≥ the CE weight on noise features at 3 or more of 4 values of u.
  - **Refuted (Spike 349, P533).** Hinge puts *more* weight on noise than CE, with and without weight decay. The prediction ignored scale invariance: slack counts relative to the margin, which CE keeps growing. It was not a consequence of Theorem 18.
- **(b) Grid–continuum bridge theorem.**
  - Use Barroero–Widmer counting in definable families to prove N_u(W) = W^{d}·vol(slack region)·(1 + O(u/W)) for the integer-weight atlas.
  - Check the error term against the exact counts of Spike 314.
  - **Done for the ℓ¹ slack body as Theorem 24 (P534)**, with exact two-sided bounds. The crossover is u ~ W^{2/3}, not u ~ W. The box and multi-unit cases remain open.
- **(c) Prior volume of exact RNN adders.**
  - Compute, by the razorquad machinery, the Gaussian prior volume of Anselmi's open sets of exact solutions for d = 2, 3.
  - Compare with the volume of the minimal threshold circuits for the same truth tables.
- **(d) Which completion does training pick?**
  - Hold out a quarter of the truth table, for n = 4–5.
  - Compare an MLP's completion with: the Gröbner normal form (graded order), the atlas's minimal threshold circuit, and the fewest-variables interpolant.
  - This separates 𝔽₂-degree simplicity from threshold-circuit simplicity.
  - Kill criterion: the test is uninformative if the first two coincide on more than 90 % of tasks.
- **(e) Lean hygiene.**
  - lean4checker replay of every `proofs/lean` module.
  - An audit of statements against prose for each theorem cited in the paper draft.
