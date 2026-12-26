# The spectral programme: one candidate for a broad theory

Bruno, 26 December 2026: "I want our big beautiful broad theory, something of the same scope as a Langlands or Erlangen or HoTT."

This note proposes one candidate, says what is already known, and lists tests that can kill it. It promises no result. A programme of that scope is earned by bridges that hold under test, one at a time.

## 1. The thread already running through our work

Read across the 12–26 December stock-take (`research/STOCKTAKE_2026-12-26.md`), one object keeps returning: **the price of copying**.

| Where | What was found | The copy |
|---|---|---|
| Synesism S2 | Size is the real place; the bounded places are the primes (Ostrowski inside P0) | multiplication of sizes |
| Synesism S2 | Frobenius lifts and p-derivations; δ-constants are the signed copies | the p-th power |
| Synesism S3 | The unit tensor is the copy map; P0's copy price is a cut metric | the GHZ / unit tensor |
| Synesism S4 | F-12: duplicators that never meet normalise; P7: graded Type:Type | contraction in a type theory |
| Synesism S6 | Univalence restores copying | identity of copies |
| Semplex U1 | P(f) ∝ Σ_θ e^{−β c(θ)}: counting at β = 0, minimum cost as β → ∞ | reuse of parameters |
| Semplex X4 | One copied update plus three readings identify what passive observation cannot | a copied update |

## 2. The existing mathematics that fits it

These are the same shape: a **preordered semiring** of resources (⊕ = choice, ⊗ = parallel composition, ≤ = "can be turned into"), and its **asymptotic spectrum**, the monotone semiring homomorphisms to the reals.
- Strassen (1988): the asymptotic preorder is exactly the pointwise order on the spectrum (duality theorem).
- Fritz (Vergleichsstellensätze I–II, 2020–23) and Vrana (2021): duality without Strassen's boundedness condition, with tropical (β → ∞ type) homomorphisms appearing in the non-Archimedean case.
- Wigderson–Zuiddam, *Asymptotic spectra* (Bull. AMS 2025): already present this as a unifying theory of tensors, graphs (Shannon capacity), quantum transformations and more. **So "asymptotic spectra unify domains" is not our idea.**
- OpenAI's arithmetic tensor geometry (December 2026) reportedly builds on Strassen's tensor work and the asymptotic spectrum of tensors; it is not yet peer-reviewed.
- Ostrowski's theorem is the spectrum of (ℕ, +, ·) in this sense; P0's "places" result is a constructive version of it.

## 3. The candidate principle (Erlangen-style)

**A theory is classified by the spectrum of its copy semiring.** Klein classified geometries by the group of transformations they leave invariant. Here a domain (number systems, tensors, type theories, learners) is presented as a preordered semiring of its resources, and two domains count as "the same theory" when their spectra match.

What would be new, if it holds, is not the duality itself but the **bridges**:
- **B1 Arithmetic.** P0 generates the semiring of sizes, and its spectrum is the places (done, Synesism S2). This is the anchor case.
- **B2 Tensors.** P0's placed copy tensors sit inside Strassen's tensor semiring. Do P0's placed functionals include spectral points beyond the known families (flattenings, support functionals, quantum functionals)?
- **B3 Type theory.** The usage/grade semirings of graded type theories (QTT, graded modal types, P7) are preordered semirings. Conjecture: a graded calculus normalises iff the duplication element is bounded at every spectral point (an Archimedean condition), so F-12 and P7 would be spectral statements.
- **B4 Learning.** Semplex's β-family would be a path between two spectral points: counting (β = 0) and the tropical point (β → ∞). Conjecture: completions at intermediate β are predicted by log-convex interpolation between the two ends (log-convexity of spectra is a Wigderson–Zuiddam theme).
- **B5 The Langlands-type statement.** The spectra in B1–B4 are matched by explicit maps: a place ↔ a tensor functional ↔ a grade bound ↔ a learner's β. That is the target, and the furthest from evidence.

## 4. Verdicts so far

### B2, test 1: is the K₂,₃ routing rate of `P0NonCut` a spectral point? **BROKEN (26 Dec).**
Vrana–Christandl (Commun. Math. Phys. 352, 2017): a product of GHZ states on hyperedges H converts asymptotically into GHZ on all parties at rate mincut(H). Any spectral point taking the value n^{φ(S)} on GHZ shared by S must therefore satisfy Σ_{e∈H} φ(e) ≥ mincut(H)·φ(V).
- K₂,₃ graph tensor: Σφ = 6 < mincut·φ(V) = 2·4 = 8.
- K₅ graph tensor: 14 < 16.
- Flattenings pass (sanity check). Script: `experiments/routing_vs_vrana_christandl.py`.

So the routing rate obeys the exact laws in `P0NonCut` (free, monotone, gluing) but not the asymptotic ones. It is not a new spectral point. `P0NonCut.agda`'s own "NOT SAID" left this open; it is now answered negatively. Lesson: exact restriction laws are far weaker than asymptotic ones. Test every candidate functional against the known asymptotic conversion rates first.

**Question this opens.** Does the Vrana–Christandl inequality force every spectral point, restricted to GHZ-on-subsets, to have an ℓ¹ (cut/star) wire metric? If yes, that is a clean theorem about the shape of tensor spectra on hypergraph states. If no, the counterexample points to where a new spectral point could live.

### B2, test 2: do the known asymptotic constraints force ℓ¹? **NO, the question stays open (26 Dec).**
A linear programme over all values φ(S) on GHZ-on-subsets for five parties (`experiments/spectral_l1_lp.py`) imposes every constraint known to me that a spectral point must satisfy:
- normalisation φ(V) = 1;
- monotonicity;
- exact gluing;
- Vrana–Christandl for every target set S, encoded exactly through LP duality;
- the matrix-multiplication upper bound on every triangle, ω·φ(S) ≥ Σ pairs, with ω ≤ 2.3714.

It still finds a profile that violates the pentagon inequality by 0.79. That profile has same-side pairs ω/3, cross pairs ω/6, the full set 1, and the K₂,₃ path metric shape. In closed form the violation is ω/3 > 0 for every value of ω. So these constraints do not force ℓ¹. Whether an actual spectral point realises such a profile is open. Every known family (flattenings, support functionals, quantum functionals) is ℓ¹ on these states.

Precise question: **is the asymptotic spectrum of k-party tensors, restricted to products of GHZ states on subsets, contained in the cut-and-star (ℓ¹) region?** A "no" needs a new kind of spectral point. A "yes" needs a new constraint beyond those above.

Prior art to read before any claim:
- Vrana, *A family of multipartite entanglement measures* (CMP 2023), and Bugár–Vrana, on functionals beyond the quantum functionals.
- Christandl–Lysikov–Steffan–Werner–Witteveen, *The resource theory of tensor networks* (2023).
- Christandl–Vrana–Zuiddam, *Universal points in the asymptotic spectrum of tensors* (2018, J. AMS 2023).

## 5. Next tests, in order (each can kill its bridge)
1. **B2-ℓ¹.** Prior-art read above. Then search for an asymptotic restriction between hypergraph GHZ products that cuts off the ω/3 profile (candidates: rates for converting GHZ on triples into EPR triangles and back, and W-type constraints).
2. **B4.** On existing Semplex completion data (Spikes 210–271), fit the counting and tropical ends separately and test whether log-convex interpolation predicts intermediate-β completions better than the fitted Gibbs law. Pre-register the margin.
3. **B3.** Write the usage semiring of the F-12 duplicator calculus. Compute its spectrum for the pools whose SN verdict is known (up to size 8), and test whether bounded duplication at every spectral point matches the verdicts.
4. **Prior art** for B3 and B4 before any claim: graded type theory semantics (Atkey, Orchard, Abel), resource theories in categorical probability (Fritz), tropical limits of Gibbs measures.
