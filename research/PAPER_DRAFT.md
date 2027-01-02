# The razor law: Occam's razor as a mismatch between the polar of the input set and the level set of the prior

*Draft, 2026-12-28. Target: COLT or JMLR. Status: working draft built from `research/NETWORK_CODIMENSION.md`; every claim cites its register row (P-numbers in `claims/REGISTER.md`) or a spike.*

## Abstract

We study how much prior mass a one-hidden-layer threshold network gives to a Boolean function f of m inputs when the network also receives u irrelevant inputs. This is the "volume" that simplicity-bias and volume-hypothesis accounts of generalisation appeal to, computed exactly.

On integer weight grids:
- the count of networks computing f is a sum, over relevant configurations, of subset-sum counts of a *slack region* (Theorem 15);
- the count is a polynomial in u whose degree is an integer invariant, the task's *gauge capacity*, equal to the dimension of the largest Hilbert cube in a slack region (Propositions 14 and 16);
- for XOR at every grid size we give the count in closed form (Theorem 12).

With real weights, the cost of irrelevant inputs is set by the tail of the weight prior, because threshold units are scale invariant (Theorem 17). For a needed unit, −log P_u is:
- u log u for priors of bounded support;
- (1 − 1/β)·u log u for tails exp(−|x|^β) with β > 1 (half of that for a Gaussian);
- Θ(u) for Laplace tails;
- Θ(u^β) for β < 1;
- Θ(log u) for polynomial tails.

The known contrast between point-mass and density priors is the bounded-support slice of this classification. Exact quadrature confirms every regime. The light-tailed coefficients 1, ¾, ½ forecast −log P_u at u = 256 to within 0.3 nats (Spikes 336, 338). On a real dataset with up to 300 noise features, a Bayesian perceptron under a Cauchy prior keeps about 5% of its weight on noise, against 88–90% under Gaussian or bounded priors, and loses half as much accuracy (Spike 337).

## 1. Introduction

Why do over-parameterised networks prefer simple functions? One family of answers is about volume: the architecture gives simple functions more parameter volume, and training samples roughly in proportion to volume. Examples are Valle-Pérez et al. (arXiv:1805.08522), and the volume hypothesis of Chiang et al. and the Bayesian-sampler view of Mingard et al., both as summarised by Scherlis & Belrose (arXiv:2501.18812), who estimate such volumes directly. These accounts estimate volumes numerically, or bound them by Kolmogorov complexity. We compute them exactly in the simplest setting where the question is sharp: how fast does the volume of a function fall as irrelevant inputs are added?

**Contributions.**
1. *Exact grid laws.* The slack-region theorem (Theorem 15) reduces every count to subset-sum counts. Corollaries: Newton positivity, degree = gauge capacity, the closed XOR count N_u = 16·S_W(u)² (Theorem 12), and a complete classification of the 39,552 width-3 tasks at m = 4 (P508).
2. *The razor-tail theorem* (Theorem 17). For scale-invariant units, the leading cost of irrelevant inputs is determined by the prior's tail. It gives exact coefficients for light tails and the regime for heavy tails.
3. *Tests.* Pre-registered numerical tests of the laws: 19 exact grid counts, 6 of them predicted before counting; importance-sampled continuous rates; exact quadrature of the tail coefficients. One real-data consequence.

**What is not new.** Point masses versus densities is a known distinction in Bayesian sparsity (Castillo & van der Vaart 2012; Castillo, Schmidt-Hieber & van der Vaart 2015, whose Theorem 7 shows the LASSO posterior contracts suboptimally). Our factorial rate for bounded densities is the small-ball volume of an ℓ¹ ball. The freezing step of Theorem 7 is the random-restriction lemma of Kane & Williams (STOC 2016). The lower-bound construction is that of Buzaglo et al. (arXiv:2402.06323). That heavy-tailed i.i.d. vectors point along the axes is asymptotic independence in extreme-value theory.

## 2. Setting

- A [w, 1] threshold network has hidden units h_j = 1[α_j·x + β_j·y ≥ t_j] and output 1[v·h ≥ t₀].
- x ∈ {0,1}^m are the relevant inputs; y ∈ {0,1}^u are inert (irrelevant) inputs.
- The network *computes f* if its output equals f(x) for every (x, y).
- On a grid, N_u(f) counts integer networks with weights in [−W, W]. With real weights, P_u(f) is the prior probability under i.i.d. weights.
- w*(f) is the least number of non-constant hidden units of a network computing f.

## 3. Exact laws on weight grids

**Theorem 15 (slack regions).** For a relevant configuration c, let A(c) ⊂ ℤ^w be the set of pre-activation shifts that keep f computed. A network computes f on every inert slice iff all 2^u subset sums of its inert weight vectors lie in A(c). Hence N_u(f) = Σ_c Φ_{A(c)}(u). When A(c) is a box, Φ factorises into per-unit counts C_{p,n}(u). The box-reduction step is machine-checked (`proofs/lean/BoxReduction.lean`, Lean 4 core).

**Theorem 12 (XOR).** N_u(W) = 16·S_W(u)², where S_W(u) = Σ_{a₁,a₂ ≤ W} Σ_{p+n = min(a)−1} C_{p,n}(u) is a polynomial of degree W − 1. It reproduces 13 counted cells and predicted 6 more before counting (Spike 314). The no-compensation step is machine-checked for two representative gate/literal configurations: an AND gate with OR- and NAND-type literals, and an OR gate with one-point literals (`proofs/lean/NoCompensation.lean`). The remaining configurations rest on the paper proof (statement audit, `proofs/lean/STATEMENT_AUDIT.md`).

**Capacity (Propositions 14 and 16).** N_u(f) = Σ_k C(u,k) F_k(f) with F_k ≥ 0, and its degree is the largest dimension of a Hilbert cube anchored at 0 inside a slack region. At m = 4 and width 3, every task is classified (P508):
- 39,392 have capacity 0;
- 96 parity-gap tasks have capacity 1, with N_u = 384 + 96u;
- 64 weight-2 tasks have capacity 2, with N_u = 7,488 + 1,968u + 192·C(u,2). Here the second dimension is a two-unit gauge direction b = (1, 0, −1).

**Fixed W, general m.** At W = 1 the counts are exponential-polynomial, 3^u·(linear in u) plus a linear term, with four classes at m = 3 (P510, P511). At W = 2 they are 5^u·(quadratic) plus a cubic, predicted at u = 9 before counting (Spike 334, P516).

## 3b. From grids to real weights (Theorems 24 and 24b)

The grid laws of §3 and the real-weight razor of §4 look different: polynomial in u at a fixed width, against u log u. They are the two orders of one double limit.

**Theorem 24 (ℓ¹ slack body).** For all u ≥ 1 and M ≥ 0,

  (2M+1)^u/u! ≤ #{v ∈ ℤ^u : ‖v‖₁ ≤ M} ≤ (2M+1)^u/u! · exp(u(u−1)(2u−1)/(6(2M+1)²)).

The lower end is the volume of the ℓ¹ ball of radius M + ½. The proof identifies the count with a Meixner–Pollaczek polynomial (DLMF 18.20.10), whose zeros lie on Re M = −½.

**Theorem 24b (symmetric box slack body).** The per-unit count C_{M,M}(u) of Theorem 15 equals ₃F₂(−u, u+1, −M; 1, 1; 1), a continuous Hahn polynomial (DLMF 18.20.9). So

  V(M+½, M+½) ≤ C_{M,M}(u) ≤ V(M+½, M+½) · exp(u(u−1)(u²−u+1)/(6(2u−1)(2M+1)²)).

*Prior art.* The two counts are Ehrhart polynomials of the cross polytope and of the type-A root polytope. Their zeros lying on Re M = −½ is known (Kirschenhofer–Pethö–Tichy 1999; Bump–Choi–Kurlberg–Vaaler 2000; Higashitani–Kummer–Michałek 2017, Examples 3.3 and 3.5). Our contribution is the identification with inert-weight slack bodies and the explicit two-sided bounds that follow from it.

Integer-weight slack counts therefore equal continuum slack volumes at the half-shifted margin, iff u³ ≪ M². The crossover between the grid regime and the continuum regime is at u ~ W^{2/3}. **Theorem 24c (asymmetric boxes).** For all u and p, n ≥ 0, V(p+½, n+½) ≤ C_{p,n}(u) ≤ V·exp(K/V). The proof uses a two-parameter three-term recurrence u²G_u = (2u−1)(a+b)G_{u−1} + ((u−1)² − (a−b)²)G_{u−2} in the shifted variables, and HKM's interlacing argument on every ray, which puts all ray zeros on the imaginary axis.

## 4. Real weights: the razor and the prior's tail

**Theorem 7 (bounded priors).** log P_u(f) = −w*(f)·u log u + O(u). Upper bound: zonotope freezing plus Brunn's theorem. Lower bound: margins.

**Proposition 13 (atom at zero).** With a spike-and-slab inert prior of atom q, log P_u = w*·u log q + O(√u).

**Theorem 17 (razor-tail).** For one needed unit, with active parameters i.i.d. from p_a and inert weights i.i.d. with a bounded density positive at 0 and a finite mean:

| tail of p_a | −log P_u |
|---|---|
| bounded support | u log u + O(u) |
| exp(−c\|x\|^β), β > 1 | (1 − 1/β)·u log u + O(u) |
| exp(−c\|x\|), Laplace | Θ(u) |
| exp(−c\|x\|^β), β < 1 | Θ(u^β) |
| \|x\|^{−1−α} | Θ(log u) |

*Proof idea.* P_u = E[G_u(μ₋(θ), μ₊(θ))], where μ± are degree-1 homogeneous margins. The small-ball volume of {Σv⁺ ≤ A, Σv⁻ ≤ B} lies between (A+B)^u/u! and (2(A+B))^u/u!. The light-tail rate is a Laplace-integral trade-off between the scale's tail exp(−s^β) and s^u/u!, optimised at s ≍ u^{1/β}. Heavy tails let the scale reach s ≍ u, where the inert weights fit at constant probability.

Corollary 17a: without masked flips, each needed unit has its own scale, so the coefficient is w*·(1 − 1/β), and likewise for the other tails. Conjecture 17b states the same for all f.

**Consequences.**
- "Densities give a factorial razor, atoms an exponential one" (P501, P502) holds only for bounded support. An untruncated Laplace prior already gives an exponential razor, and a Gaussian gives half the factorial one.
- For volume-based accounts of generalisation, the choice between a Gaussian and a uniform measure is not cosmetic: it halves the cost of irrelevant inputs per needed unit.

## 4b. The razor law (Theorem 18) and depth (Propositions 19–21)

Theorem 17 is one row of a two-exponent law. Let p be the exponent of the slack body, decided by what "computing f" means: ℓ¹ for exact correctness on all Boolean inputs, ℓ² for correctness with high probability over random inputs. Let β be the tail exponent of the prior. Then

  −log P_u ≍ (1/p − 1/β)·u log u (β > p),  u (β = p),  u^{β/p} (β < p),  log u (polynomial tails).

- The description-length razor is the critical line β = p.
- Because P_u is the share of the prior's level-set body (an ℓ^β ball for i.i.d. generalised-normal weights) that lies inside the function's cone, the coefficient 1/p − 1/β is a difference of volume exponents (Proposition 20).
- Depth acts on β. A product of L factors with tail exponent β has tail exponent β/L, so Gaussian depth L behaves like β = 2/L (Proposition 19).
- Only along a privileged basis: dense Gaussian layers are rotation invariant and leave the razor at its depth-1 value (Proposition 21). This matches the implicit bias of gradient descent: the hard-margin SVM "regardless of depth" for fully connected networks, and ℓ_{2/L}-type bridges for convolutional ones (Gunasekar et al., arXiv:1806.00468).

*Dual-norm reading (Theorem 18′).* If the irrelevant inputs range over a symmetric convex set Y, the slack body is its polar. For ℓ^q balls, p = q/(q − 1): the Boolean cube gives ℓ¹, the Euclidean ball gives ℓ², and one-hot inputs give ℓ^∞.

*Several units (Theorem 22).* For XOR in [2,1] networks the prior mass factorises exactly into two single-unit masses (no compensation, real weights), so the razor coefficient doubles. Measured (Spike 344): 1.9986, 1.4968, 0.9817 and 0.000, against 2, 1.5, 1 and 0.

*Evidence.*
- p = 3 and 4, exact quadrature (Spike 343): c = 0.332, 0.082 (prediction 1/12), 0.2485 and −0.001, against ⅓, 1/12, ¼ and 0. Cauchy rates 0.699 and 0.521 per doubling against 0.693 and 0.520. One miss: u^{1/4} is unresolvable at u ≤ 256.
- Trained gated MLPs (Spike 345): with 300 noise features, two input gates keep breast-cancer accuracy at its noise-free value (0.941 against 0.940) and put 1.6% of the first-layer weight on noise for digits. Extra dense layers change nothing.
- p = 2, exact quadrature (Spike 339): c = 0.4986, 0.2488, −0.0007 against ½, ¼, 0; Laplace γ = 0.485 against ½; Cauchy +1.054 per doubling against 1.040.
- Depth, exact quadrature (Spike 340):
  - depth 2 has c = −0.002 (the MDL line);
  - depths 3 and 4 have γ = 0.691 and 0.516, against ⅔ and ½;
  - the prior cost of 256 irrelevant inputs is 780, 393, 180 and 106 nats for depths 1–4;
  - the depth-4 constant converges slowly (ratio to the matched prior 1.15 at u = 256).
- Real data, Bayesian (Spike 341): depth-3 diagonal Gaussian perceptrons keep 47% of their weight on 300 noise features (depth 1: 88%), with accuracy 0.930 against 0.896.
- Gradient descent (Spike 342): diagonal depth lowers the noise share from 0.878 to 0.814 to 0.717; dense depth 2 gives 0.883.

## 5. Experiments

- **Grid counts** (Spikes 290–334): 19 exact XOR cells; full width-3 classification; exponential-polynomial laws predicted out of sample.
- **Continuous rates** (Spikes 300, 301): importance-sampled slopes −0.94 ± 0.23 (AND, w* = 1) and −2.08 ± 0.35 (XOR, w* = 2), against −1 and −2.
- **Atom against density** (Spikes 309, 318, 320): an atom changes the form of the razor; a truncated density only rescales it.
- **Tail coefficients** (Spike 336): exact quadrature for a single AND unit with five active-weight tails, u = 8 … 128.
  - Heavy tails, as registered: untruncated Laplace gives −log P_u/u → 1.53 (exponential, no atom); Cauchy adds 2.13 per doubling of u (prediction ≈ 3 ln 2 = 2.08); the tails are ordered as predicted.
  - Light tails: the registered two-point statistic missed c = 1, 0.75, 0.5 by 0.13–0.18, because it ignores a b·log u correction (b ≈ 2–3).
  - A post-hoc fit including log u gave 0.997, 0.746, 0.489.
  - *Out of sample (Spike 338):* with c fixed at its theoretical value, the forecasts of −log P_256 were within 0.036, 0.068 and 0.286 nats (0.034 for Laplace). The free fit on u = 32…256 gives 0.999, 0.748, 0.494.
- **Real data** (Spike 337): breast-cancer, 60 training points, u ∈ {0, 30, 100, 300} noise features; posteriors from exact Gibbs sampling.
  - At u = 300 the test accuracy is 0.923 (Cauchy), 0.890 (Gauss) and 0.887 (cube).
  - The noise share of ‖θ‖² is 0.05, 0.88 and 0.90.
  - The Gauss–cube contrast is within split-to-split noise.

### 5b. What training adds to the prior (small n, exact atlas)

*Prior work.* Networks sample roughly like the Bayesian posterior under the initialisation prior, and that prior favours simple functions: Valle-Pérez, Camargo & Louis 2019; Mingard et al. 2021 and 2025; Dingle, Camargo & Louis 2018 for input–output maps. Comparing random and trained networks at *equal normalised loss* is due to Chiang et al. (ICLR 2023, known to us through Peleg & Hein). Peleg & Hein (ICML 2024) dispute the match and note that random sampling hardly ever reaches trained margins. Pakman et al. (ICML 2026) sample weight space by Wang–Landau, conditioning on training accuracy. This section reaches trained margins by rare-event sampling and compares per function, on an exact atlas.

**The descriptive law.** Trained completions follow P(f) ∝ exp(−β·PN(f)), with PN the minimum ℓ₁ path norm at margin 1.

- β = 3.26 was fitted once at n = 4, width 8, and never refitted. It transfers to n = 6 (P348) and to 200 fresh n = 4 tasks with up to half the seen labels flipped, where it predicts about as well as 20 other trained seeds (P561).
- Earlier drafts reported a separate "razor" on essential variables. It was a stand-in for path norm: once path norm is in the law, its coefficient falls from 3.0–3.5 to between −0.41 and +0.28 for GD, Adam and AdamW (P560, P562).

**The zero-constant rule.** Condition the initialisation distribution on fitting the data with the trained nets' own normalised margin. The margin is measured on seen inputs of other seeds; nothing is fitted.

| setting | plain prior | margin-conditioned | path norm, frozen β |
|---|---|---|---|
| n = 4, 200 fresh tasks (P561) | −1.656 | −1.227 | −1.063 |
| n = 6, 100 tasks (P563) | −1.143 | −0.933 | −0.932 |

(Log-likelihood per trained net, nats.)

- It explains why GD selects more sharply than Adam (P562).
- It does **not** explain why GD keeps sharpening while its margin stays flat (P562).
- At n = 4 it predicts worse than the path-norm law, by 0.09–0.16 nats per net (P561).
- **Width (P565).** β is not universal: measured at widths 4, 16 and 32 it is 2.82, 3.57 and 3.91. The margin-conditioned prior implies 2.64, 3.95 and 4.53, so it follows the trend but overshoots at large width, and it trails the frozen path-norm law by 0.08, 0.16 and 0.28 nats. The registered test missed its sampler-precision gate at widths 16 and 32, so these comparisons are exploratory.
- **What sets β is open (P566, P568).** A law in the raw margin and a law in the normalised margin were each tested with frozen constants and both failed. Across ten recipes that all fit the data, β runs from 1.56 to 5.15.
- **Label noise (P567).** At n = 6 with 2–8 of 58 labels flipped, the path-norm law agrees with trained nets no better than the plain prior does, and β falls to about 2.2.

## 6. Limitations and open problems

- Theorem 17 is proved for one needed unit and for networks without masked flips. The general upper bound (Conjecture 17b) needs freezing with free unit scales.
- The real-data test supports only the heavy-tail end. The factor 2 between Gaussian and bounded priors is not resolved there.
- Learning dynamics are a separate question. Gradient training is not Bayesian sampling (Scherlis & Belrose, Appendix A.3). Our training-side observations (P509, P517) are small, tanh-only effects and are not claimed here.
- Grid laws for general W and m: the degree pattern of the exponential-polynomial law beyond W = 2 is open. So are a human proof of the weight-2 capacity bound and the width-4 capacities.

## References (read; see `charter/LITERATURE_REVIEW.md` §5)

Buzaglo et al. arXiv:2402.06323 · Castillo & van der Vaart, Ann. Statist. 2012 (arXiv:1211.1197) · Castillo, Schmidt-Hieber & van der Vaart, Ann. Statist. 2015 (arXiv:1403.0735) · Erdős 1945 (Littlewood–Offord) · Gardner 2002 (Brunn–Minkowski) · Kane & Williams, STOC 2016 (arXiv:1511.07860) · Meyer & Wintenberger arXiv:1907.00686 · Scherlis & Belrose arXiv:2501.18812 · Valle-Pérez et al. arXiv:1805.08522.
