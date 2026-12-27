# The Copy-Frobenius Programme: computation and learning as arithmetic geometry over the One

**Date:** 2026-12-26 · **Status:** speculative programme, written at Bruno's request for "our own Weil conjectures". **Nothing here is established unless it is marked as a known theorem with a citation.** None of it is in `claims/REGISTER.md`. Each conjecture names the first test that could kill it. Those tests are spikes still to be pre-registered.

---

## 0. The assertion

> **Every model of computation is a geometry over the One. Every task is a subvariety of it. Counting the programs that solve a task is counting points, and a single cohomology theory governs those counts at every "place". At the place q = 2 that is algorithmic probability. At q → ∞ it is formula size. At the real place it is Bayesian learning. Under copying it is Strassen's asymptotic spectrum.**
>
> **The Frobenius of this geometry is copying.**
>
> **Complexity is codimension. Occam's razor is the Lang–Weil estimate. Simplicity bias is purity. The stages of training are monodromy. The matrix multiplication exponent is 2 exactly when one motive is pure. Lower bounds are Hodge-index inequalities.**

Weil saw that counting solutions of equations over finite fields F_q obeys laws that only make sense if the equations have a topology, with Frobenius acting on its cohomology. The rest of this note argues that counting *programs* obeys laws of the same shape, makes the dictionary explicit, and states ten conjectures (CF1–CF10).

---

## 1. Why this shape: five results that read as shadows of one statement

Each item below is a known result in its own field. Read side by side, they look like local components of a single global statement.

1. **The place q = 2: Levin's coding theorem.** The universal a priori probability satisfies m(x) = 2^{−K(x)+O(1)}. Probability of an output under random programs is an exponential in the shortest-program length. (Li & Vitányi, ch. 4.)
2. **The place q → ∞: Kozik's theorem on random And/Or trees.** Take the limiting distribution of And/Or formulas over k variables. The probability of a Boolean function f is p_k(f) ~ c_f · k^{−(L(f)+1)} as k → ∞, where L(f) is the size of the smallest formula for f. Almost every formula for f is a minimal formula with a large inert subtree plugged in. (Kozik 2008, "Subcritical pattern languages for And/Or trees"; restated as Theorem 3 in Genitrini–Mailler, arXiv 1507.08448, which I read.)
   - In Weil's language: **the point count is q^{−codimension}, and the codimension is the complexity.**
3. **The real place: Watanabe's singular learning theory.** The Bayesian free energy is F_n = nL_n + λ log n − (m−1) log log n + O_P(1). Here λ is the real log canonical threshold of the loss, an invariant from resolution of singularities.
   - Troiani & Murfet (arXiv 2609.01666, Sep 2026; read in full) show that the Solomonoff sum contains Riemann sums for every computable model's evidence. So −log M(Xⁿ) ≤ nL_n + λ log n + … The real-place invariant sits inside the q = 2 object.
4. **Copying: Strassen's asymptotic spectrum.** Asymptotic rank is the maximum over the monotone semiring homomorphisms F (spectral points). They are multiplicative under tensor power: F(T^{⊗n}) = F(T)^n. Frobenius eigenvalues of a product of varieties are the pairwise products of the factors' eigenvalues; Manin (Astérisque 228, 1995) asks for a tensor category of motives with exactly that rule.
   - So the spectrum behaves like a set of eigenvalues of an operator, and tensor power behaves like iterating Frobenius.
5. **The empirical layer.**
   - Input–output maps across science are exponentially biased towards simple outputs: P(x) ≲ 2^{−aK̃(x)−b} (Dingle, Camargo & Louis, Nat. Commun. 2018). Neural parameter–function maps show the same bias (Valle-Pérez et al. 2018).
   - Humans' difficulty in learning Boolean concepts tracks their minimal formula size (Feldman, Nature 2000).
   - In this repository (P340, Spike 210), nets' completions follow P(f) ∝ exp(−β·cost − κ·kernel distance). That is a two-term law: a leading Occam term plus a correction.

No existing framework derives all five from one object. This programme proposes the object.

---

## 2. The dictionary

| Weil / arithmetic geometry | Computation and learning |
|---|---|
| a variety X over Z | a model of computation M (formulas, circuits, Turing machines, networks, tensor decompositions, proofs) |
| a closed subvariety | the programs that solve a task f: X_f ⊂ M |
| the field F_q | a resource with q symbols: q input variables, a q-letter weight alphabet, a q-dimensional register |
| #X(F_q) | N_s(f; q) = the number of size-s programs over the q-resource that compute f |
| dim X | the dimension of program space at size s, i.e. its free choices |
| codim of the subvariety | **the complexity C_M(f)** (Kozik: exponent L(f)+1) |
| number of top-dimensional components | number of minimal programs up to symmetry (Kozik's c_f) |
| the Lefschetz motive L (#A¹(F_q) = q) | **one fresh, inert variable**: a resource the program may touch without effect |
| F_1, the "field with one element" (q → 1) | the pure wiring of a computation: shape without content, **the One** |
| Frobenius x ↦ x^q, and F_q ⊂ F_{q^n} | **copying**: running n copies, the tensor power T ↦ T^{⊗n}, Weil restriction of the resource |
| Frobenius eigenvalues | Strassen spectral points F(T) |
| Riemann hypothesis (purity: weights fixed) | every task shares the model's critical radius, and the corrections come in fixed weight steps |
| places of Q (2, 3, …, ∞) and the product formula | places of learning: q = 2 (Kolmogorov), q → ∞ (formula size), real (Watanabe λ), p-adic (Igusa) |
| monodromy of a Milnor fibre | training dynamics near a singular solution set |
| comparison theorem (étale ≅ singular cohomology) | discrete program counts ≅ topology of continuous solution manifolds of networks |
| hard Lefschetz, Hodge index | adding inert copies (padding) and positivity, hence log-concavity of program counts |

---

## 3. The conjectures

Each entry gives: the **statement**; **shadow**, what is already known; **test**, the first falsifiable instance; and **kills it**, what would refute it.

### CF1. Programs are polynomial-count objects over the One
- **Statement.** For a model M and a task f on m relevant inputs, N_s(f; q) is a polynomial in q. It is the E-polynomial of a genuine geometric object 𝒳_{f,s}, a variety or stack over Z, in the sense of Katz's theorem: a polynomial point count is an E-polynomial. Expanded in powers of (q − 1), the "torus basis", its coefficients are non-negative. Its value at q = 1 counts the pure-wiring skeleta: the F_1-points, the computation seen from the One.
- **Shadow.** For formulas, polynomiality is easy: N_s(f;q) = Σ_j a_j (q − m)_j, where a_j counts canonical formulas with j inert variables. The content is the positivity and the geometric realisation. Precedent: Hausel–Rodriguez-Villegas count character varieties over F_q, and the resulting polynomials carry hidden positivity and duality.
- **Test.** Compute N_s(f;q) exactly for every f on ≤ 2 relevant variables and s ≤ 9 leaves.
- **Kills it.** A negative (q−1)-coefficient.

### CF2. Complexity is codimension (Lang–Weil for programs)
- **Statement.** For every model M, at fixed large s, N_s(f; q) = c_f · q^{d_M(s) − C_M(f)} · (1 + O(q^{−1/2})).
  - d_M(s) depends on the model alone. C_M(f) is the minimal cost of f in M. c_f is the number of minimal programs up to the model's symmetries.
  - This applies to quantised neural networks too: #{w ∈ grid_q^D : net_w = f} ~ c_f q^{D − λ_q(f)}. Here λ_q is an *arithmetic learning coefficient*, and the conjecture says λ_q equals the minimal circuit cost.
- **Shadow.**
  - Kozik's theorem is CF2 for And/Or trees, with s → ∞ taken before k → ∞.
  - Levin's coding theorem is a q = 2, non-asymptotic relative.
  - Simplicity bias and Feldman's human data are noisy instances.
- **Test.** On the semplex n = 4 atlas, where minimal threshold-circuit costs are exact, count integer-weight threshold networks with weights in [−q, q] computing each f, for q = 1…8. Regress the log count on log q. Prediction: the slopes are ordered exactly by minimal cost, with ρ ≥ 0.9.
- **Kills it.** Slopes uncorrelated with cost (ρ < 0.5).

### CF3. Rationality, duality and a Riemann hypothesis for programs
- **Statement.** The program zeta Z_f(q; t) = Σ_s N_s(f; q) tˢ is algebraic in t for tree-like models and D-finite for DAG-like ones. It satisfies a functional equation exchanging f with its dual: the De Morgan dual for formulas, the transpose for tensors, data and model for learners.
  - **RH form.** The dominant singularity ρ_M is the same for every task. f changes only amplitudes and the polynomial corrections. The subleading singularities sit at radii spaced by fixed weight steps.
- **Shadow.**
  - Chomsky–Schützenberger gives algebraicity for tree grammars.
  - The existence of the Lefmann–Savický limiting distribution says all tasks share And/Or trees' singularity. That is the universality half of the RH form.
  - Denef's rationality of Poincaré series is the arithmetic precedent.
- **Test.** Compute the singular expansion of Z_f for And/Or trees and threshold formulas. Check whether the subleading exponents are equally spaced.
- **Kills it.** Task-dependent dominant radii in any recursive model.

### CF4. Weights are the Occam hierarchy (the two-term law is a weight decomposition)
- **Statement.** N_s(f;q) = Σ_w (−1)^w Tr(Φ_q | H^w_s(f)).
  - The top weight carries the minimal programs: the cost term.
  - The next weight carries the one-defect programs: minimal programs with one local modification.
  - That second term is the smooth "kernel" term of P340's law P(f) ∝ exp(−β cost − κ kernel).
  - **Prediction:** at the counting end (β = 0, Bayesian sampling) the ratio κ/β is a rational number fixed by the model's weight step. It is not a free fit.
- **Shadow.**
  - P340 (Spike 210) needs exactly two terms.
  - The β and κ of P344 (Spike 214) move with laziness under gradient descent, which is a non-equilibrium departure. This conjecture is about equilibrium sampling only.
- **Test.** Exact Bayesian (β = 0, uniform-prior) completions at n = 4 from Spike 269's frozen Gibbs samples. Fit (β, κ) and compare κ/β with the weight step computed from one-defect counts.
- **Kills it.** κ/β incompatible with every small rational, or an unstable fit.

### CF5. Copying is Frobenius; Strassen's spectrum is its spectrum; ω = 2 is purity
- **Statement.** Let N_r(T; q) be the number of rank-r decompositions of a tensor T over F_q. It counts points of the fibre X_{T,r} of the r-term addition map, which is an honest variety, so Deligne's theorems apply to it.
  - **CF5a.** The two Frobenii, arithmetic (q ↦ qᵐ) and copying (T ↦ T^{⊗n}), are compatible. Every tensor T carries a spectral measure μ_T on the asymptotic spectrum Δ with a trace formula, R_mot(T^{⊗n}) = ∫_Δ F(T)ⁿ dμ_T(F), for a motivic rank R_mot built from the N_r. Strassen duality, R̃(T) = max_F F(T), is then the largest-eigenvalue statement.
  - **CF5b, purity.** T is pure when μ_T is concentrated where the spectral points take cut-metric (ℓ¹) values on its hypergraph substructure. **ω = 2 if and only if the matrix multiplication motive is pure.**
- **Shadow.**
  - The B2 work in this repository proved the k = 3 case of CF5b in elementary form. On three parties the triangle perimeters of spectral points fill [2, ω], cut profiles have perimeter exactly 2, so "every 3-party spectral profile on graph tensors is a cut profile" ⟺ ω = 2 (`research/SPECTRAL_PROGRAM.md` §4).
  - At k = 5 a non-cut profile survives every known constraint, even with ω = 2 imposed (pentagon violation 2/3).
  - CF5 therefore predicts a dichotomy. Either purity forces cut profiles, which needs a new constraint, or that profile is a genuinely *impure* spectral point, which needs a new kind of spectral point. Spectral points beyond the quantum functionals exist for k ≥ 4 (Alman–Li–Pratt, arXiv 2604.01386; Botero–Christandl–Fraser–Leigh–Nieuwboer, arXiv 2604.18283).
- **Test.**
  1. Compute N_7(⟨2,2,2⟩; q) for q = 2, 3, 4, 5. By de Groote, rank-7 decompositions of 2×2 matrix multiplication form one orbit, so the count should be an explicit polynomial in q from orbit–stabiliser.
  2. Then test CF5a's growth law on ⟨2,2,2⟩^{⊗2} over F_2, where flip-graph data exist (Kauers–Moosbauer).
- **Kills it.** N_r(T; q) not polynomial for a single-orbit T, or no consistent μ_T.

### CF6. Adelic complexity: learning coefficients at every place
- **Statement.** A task f computed by a model defined over Z has a learning exponent at every place:
  - λ_∞: Watanabe's real log canonical threshold;
  - λ_p: the largest pole of Igusa's p-adic zeta ∫ |K|_p^s;
  - λ_q: the point-count exponent of CF2;
  - λ_AIT: Kolmogorov complexity, through the coding theorem.

  These are local components of one global invariant, a *height of f*. The defects between places obey a product formula, and **learnability is a local-global property**: f is learnable with sample complexity governed by its height iff it is learnable at every place.
- **Shadow.**
  - Denef–Loeser: p-adic and complex log canonical thresholds agree for almost all p. The real one can be larger.
  - Finite-field counts see dimension (Lang–Weil), while integrals see log canonical thresholds. The gap between the two is the "singularity defect", and generalisation lives in that gap.
- **Test.** Reduced-rank regression K(A,B) = ‖AB − C‖² is closed form at both places:
  - the real-place RLCTs are known exactly (Aoyagi & Watanabe 2005);
  - the F_q point counts of {AB = C} are classical matrix-product fibre counts.

  Tabulate λ_∞, λ_p and λ_q over ranks and sizes, and look for the product formula.
- **Kills it.** No integer or rational relation among the three exponents across the family.

### CF7. Training stages are monodromy
- **Statement.** Transplant the Igusa–Denef–Loeser monodromy conjecture.
  - The poles of a learning zeta ζ(z) = ∫ K(w)^z φ(w) dw give eigenvalues exp(2πi·pole) of the monodromy of K's Milnor fibre.
  - The developmental stages of training (plateaus of the local learning coefficient; Hoogland et al., TMLR 2025) visit strata whose learning coefficients are those poles.
  - The order of the stages is governed by the monodromy.
- **Shadow.** Stagewise development with LLC plateaus is observed in transformers. Dynamical and Bayesian transitions coincide in the toy model of superposition (Chen et al. 2023).
- **Test.** For the toy model of superposition, compute the poles of ζ by resolution, and the monodromy of K numerically. Compare both with the measured stage LLCs.
- **Kills it.** Measured stage LLCs that are not poles.

### CF8. Comparison theorem: counts equal the topology of continuous solution sets
- **Statement.** The Betti numbers of complexity cohomology are those of the real and complex solution set {w : net_w = f} of the continuous model of minimal width. In particular, the number of connected components of the exact-solution set, modulo permutation and scale symmetries, equals c_f: the number of minimal programs up to symmetry, the leading coefficient in CF2.
- **Shadow.** Mode connectivity in deep learning, i.e. connected low-loss sets in wide nets, is the large-width case: H⁰ becomes trivial once width exceeds the minimum.
- **Test.** On the semplex n = 4 atlas, which has exact minimal threshold circuits and their counts, sample exact solutions of minimal-width ReLU or threshold nets for a few dozen f. Cluster the solutions into components modulo symmetry and compare with the number of minimal circuits. This is the cheapest test in the list.
- **Kills it.** Component counts unrelated to minimal-circuit counts.

### CF9. A Kähler package for computation; lower bounds as Hodge-index inequalities
- **Statement.**
  - Complexity cohomology carries a Lefschetz operator: **adding an inert copy**, i.e. padding a program with a subterm that is copied but never fires.
  - It obeys hard Lefschetz and the Hodge–Riemann relations.
  - Consequence: the coefficients of N_s(f; q) in the binomial basis are **log-concave**, as Huh proved for chromatic polynomials (2012) and Adiprasito–Huh–Katz for matroids (2018).
  - A complexity lower bound C(f) > s is a vanishing statement, H^{top}_s(f) = 0. Proving it is a positivity or Hodge-index argument.
  - Complexity cohomology is not computable in time poly(2ⁿ) from the truth table, so such arguments are not "natural" in Razborov–Rudich's sense. That is the same escape Geometric Complexity Theory claims.
- **Shadow.**
  - Spike 273 (P444) found that the only harmless duplication in F-12's calculus is the copying of *neutral* terms. Copies that never fire are exactly the padding this conjecture calls the Lefschetz operator.
  - A chromatic polynomial is the point count of a graphic arrangement complement, and a formula count is a constrained colouring of a tree by variables. Formula counts and chromatic polynomials have the same shape.
- **Test.** With CF1's data, test log-concavity of the binomial-basis coefficients of every N_s(f;q).
- **Kills it.** Any failure of log-concavity in a polynomial with ≥ 4 terms.

### CF10. Everything over the One (Synesism)
- **Statement.**
  - The base of the theory is the One, F_1.
  - The copy map is the unique object of weight 0: copying is free, as in the Euclidean-spectrum note's "the unit is free, departure is priced by extent".
  - Every model of computation is a base change of the One along a resource.
  - The Grothendieck ring of complexity motives is generated by two classes: the point (the One) and L (one fresh, inert variable). It has two operations: partition, which splits a resource (⊕), and conjoinment, which composes resources (⊗).
  - Complexity is weight: departure from the One, priced by extent.
- **Shadow.**
  - Synesism's canon has exactly two fundamental operations, partition and conjoinment (audit wave 1).
  - The P0 work identifies Frobenius with "copy n, then multiply" (`P0Frobenii`).
  - The Euclidean spectrum note prices departure from the unit by extent.
- **Test.** This is the most philosophical item. It becomes testable through CF1: the q = 1 values and the (q−1)-expansions should be generated by the point and L alone.
- **Kills it.** A program count that needs a third generator.

---

## 4. What it would found

1. **Arithmetic learning theory.** Generalisation as point counting. Learning coefficients at every place, a height of a function, local-global principles for learnability, and the product formula as a conservation law of inductive bias.
2. **Complexity motives.** Reductions as correspondences, parallel composition as Künneth, and the copy semiring as the Grothendieck ring. The spectral programme (`research/SPECTRAL_PROGRAM.md`) is its "realisations" chapter.
3. **Copy-Frobenius dynamics.** Asymptotic spectra as Frobenius spectra, with purity as the organising question. ω = 2, the asymptotic rank conjecture and the cut structure of hypergraph spectra would become one question about weights. Björklund–Kaski (2024) show that the asymptotic rank conjecture and the set cover conjecture cannot both hold; such links would become statements about one motive.
4. **Hodge theory of programs.** Lefschetz padding, log-concavity, and lower bounds by positivity.
5. **Monodromy of training.** Developmental stages from singularity theory, a predictive theory of when a network will change what it computes.
6. **Beyond mathematics.**
   - Physics: Baez–Stay's algorithmic thermodynamics and Tadaki's partial randomness Ω(D), whose phase transition sits at D = 1, become CF3's critical radius: a Hagedorn point of programs.
   - Biology: genotype–phenotype simplicity bias (Dingle et al.; Johnston et al., PNAS 2022) becomes Lang–Weil plus purity.
   - Cognition: Feldman's Boolean-complexity law becomes CF2 at the "human place".

---

## 5. What is not new, and what may be

**Not new; used here.**
- Watanabe's algebraic geometry of learning.
- Murfet and collaborators: programs as singularities (arXiv 2504.08075), MDL ↔ SLT (arXiv 2510.12077), Solomonoff ↔ singular integrals (arXiv 2609.01666).
- Random Boolean formulas: Lefmann–Savický, Chauvin–Flajolet–Gardy–Gittenberger, Kozik, Genitrini–Mailler.
- Simplicity bias (the Louis group). Algorithmic thermodynamics (Baez–Stay; Tadaki).
- Geometric Complexity Theory (Mulmuley–Sohoni). Asymptotic spectra (Strassen; Wigderson–Zuiddam).
- F_1 (Connes–Consani, Borger). Hodge theory of matroids (Huh and coauthors). The monodromy conjecture (Igusa, Denef–Loeser). Katz's polynomial-count theorem. Manin's tensor category of zetas.

**Possibly new.** I searched and found no source for any of the following, which is not proof that none exists:
- program counts over a q-resource read as point counts, with q as the Lefschetz motive and complexity as codimension *for every model*;
- copying as Frobenius, with Strassen's spectrum as a Frobenius spectrum and ω = 2 as purity, including the k = 3 equivalence proved in this repository;
- learning coefficients at every place, with a product formula;
- training stages as monodromy;
- padding (inert copies) as a Lefschetz operator, with log-concavity predictions;
- a comparison theorem between discrete counts and continuous solution-set topology.

---

## 6. Risks, stated plainly

- **CF2 may be shallow.** For tree models it may follow from Kozik-type pattern arguments without any cohomology. The cohomology earns its place only if CF4 (weights), CF8 (comparison) or CF9 (log-concavity) hold. Those are the decisive tests.
- **CF5 may be ill-posed.** The asymptotic spectrum is a compact space, not a finite set, and no motivic rank with a trace formula is known. CF5b's purity reading of ω = 2 could be a restatement without leverage. The k = 3 equivalence shows only that it is not empty.
- **The natural-proofs escape is a hope.** It is not an argument.
- **Earlier refutations.** Several earlier "unifications" in this project were refuted (P006, B3's equivalence in Spike 273). This programme is a source of tests, not a result.

---

## 7. First moves (each is a spike to pre-register; cheapest first)

1. **CF8 + CF2 on the semplex atlas.** Component counts of minimal-width exact-solution sets versus numbers of minimal circuits, and grid-count slopes versus minimal cost. It uses existing code and exact data.
2. **CF1 + CF9 on formulas.** Exact N_s(f; q) for f on ≤ 2 relevant variables, s ≤ 9. Check (q−1)-positivity and binomial-basis log-concavity. A single failure kills each conjecture.
3. **CF6 on reduced-rank regression.** Closed-form λ_∞ (Aoyagi–Watanabe) against F_q point counts and p-adic λ_p. Look for the product formula.
4. **CF5 on ⟨2,2,2⟩.** The polynomial count of rank-7 decompositions over F_q from de Groote's single-orbit theorem, then the tensor square over F_2.

## Sources read for this note (2026-12-26)

- Troiani & Murfet, *Solomonoff Induction and Singular Integrals*, arXiv 2609.01666 (full text).
- Genitrini & Mailler, *Generalised and Quotient Models for Random And/Or Trees…*, arXiv 1507.08448 (Theorem 3, Kozik's result).
- Dingle, Camargo & Louis, Nat. Commun. 9:761 (2018) (abstract and bound).
- Hoogland et al., *Loss Landscape Degeneracy and Stagewise Development in Transformers*, arXiv 2402.02364 (abstract).
- Alman–Li–Pratt, arXiv 2604.01386, and Botero et al., arXiv 2604.18283 (see `charter/LITERATURE_REVIEW.md` §5, 2026-12-26).
- Manin, *Lectures on zeta functions and motives*, Astérisque 228 (search abstract only).

Cited from standard knowledge, not re-read today: Levin's coding theorem, Watanabe 2009, Katz's theorem (appendix to Hausel–Rodriguez-Villegas 2008), Huh 2012, Adiprasito–Huh–Katz 2018, Denef–Loeser, Razborov–Rudich 1997, Mulmuley–Sohoni, Baez–Stay 2010, Tadaki 2002, Feldman 2000, Aoyagi–Watanabe 2005, de Groote 1978, Björklund–Kaski 2024, Johnston et al. 2022.

Mouseion's search timed out during this session, so library checks for these sources are still to do.

---

## 8. First results (Spikes 274–277, 26 Dec 2026)

| Test | Conjecture | Verdicts | What came out |
|---|---|---|---|
| Spike 274, And/Or formulas, m = 2, s ≤ 7 (P445) | CF2, CF1, CF9 | 4 HELD (H274.2 vacuous) | The count over u inert variables has degree exactly s − 1 − L(f) at every finite size: Kozik's codimension L+1, exactly. Coefficients are non-negative (cell-paving) and log-concave. Not positive in the total variable count q. |
| Spike 275, n = 4 atlas, cost-3 classes (P446) | CF8 | 2 NEITHER | Components = minimal circuits in exactly 64/128 classes; elsewhere up to 1,422 first layers merge into 1–4 components; ρ = 0.62. "Minimal program" must be taken modulo don't-care moves. |
| Spike 276, reduced-rank regression, 32 cases (P447) | CF6 | 2 HELD | Finite-field codimension = p-adic exponent = 2λ in every case. This independently checks Treisman's theorem (arXiv 2612.21638); the identification is his for RRR. No defect, so the product formula is untested. |
| Spike 277, ⟨2,2,2⟩ rank 7 over F_q (P448) | CF5, CF1 | 2 HELD | One orbit at q = 2, 3 (36 and 2,304). Stabiliser 36 at q = 2, 3, 5. Polynomial count q³(q²−1)³/6. |

**Reading.**
- The "complexity is codimension" core now has exact finite instances in three different models:
  - formulas (degree = s − 1 − L);
  - linear networks (2λ = codim, all places);
  - matrix multiplication (a polynomial-count variety).
- The comparison theorem (CF8) is the first conjecture to meet resistance. Its discrete side needs redefining.
- None of these results goes beyond what known theorems or symmetry would suggest: Kozik, Treisman, de Groote.
- The tests that could show the programme predicting something new are still ahead:
  - CF4's weight ratio;
  - CF8 with quotiented circuits;
  - CF7's monodromy;
  - the Lang–Weil constant at m ≥ 3.

### Second round (Spikes 278–281, 26 Dec 2026)

| Spike | Conjecture | Verdicts | What came out |
|---|---|---|---|
| 278 (P449) | CF2 at m = 3 | 1 BROKEN, 3 HELD | Degree = s − 1 − L in 470/470 pairs; positivity and log-concavity replicate. The Lang–Weil constant is **not** #min × a shape factor: orbit-dependent weights of 1.05–1.25. |
| 279 (P450) | CF3/CF4, RH form | 1 BROKEN, 1 NEITHER | 40% of program counts have complex roots, so no naive Riemann hypothesis. Interlacing in 75% of pairs. |
| 280 (P451) | CF8, discrete partner | 1 BROKEN, 2 NEITHER | Components mostly count gate types, AND-like versus OR-like (83%). |
| 281 (P452) | CF7, ordering | 2 HELD | Gradient descent climbs the codimension ladder in 98% of 618 runs and is stagewise in 91%. |

The bolder next round is `research/OCCAM_CORRESPONDENCE.md`.

### State after the 27 Dec push: two codimension laws

| Model | Counting law (inert inputs u) | Complexity measure | Status |
|---|---|---|---|
| ∧/∨ formulas | polynomial: deg_u N = s − 1 − L(f); exact leading coefficient (Theorem 2) | minimal leaf count L | **proved** (P458 in Lean; P460, P461) |
| ∧/⊕ formulas | polynomial; law governed by complexity with free negation plus gadget cost | L with free negation | predicted and confirmed exactly (P462, P463); unproved |
| threshold networks [w,1], weights in [−W, W] | exponential: log_{2W+1} N_u / u → w − w*(f) | minimal width w* | **proved** for every width and W (Theorem 6, paper; via Erdős's Littlewood–Offord bound). w = 2 cores in Lean: walk lemma (Theorem 3), Theorem 4 and the Theorem 5 core. Exact constancy for w = 2, W = 1 (Theorem 3, P467); exact at w = 3 (P468) |

In each model, a uniform measure over programs with many inert inputs is an exact Occam prior on that model's own complexity measure. After the second 27 Dec push, this is a theorem in two of the three models (∧/∨ formulas, one-hidden-layer threshold networks).
