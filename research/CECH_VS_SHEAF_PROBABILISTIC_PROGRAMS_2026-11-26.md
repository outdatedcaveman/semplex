# Theorem-Level Comparison: `CechNerveRingBridge.lean` vs `arXiv:2611.30692` & Anti-Circularity Audit

This note fulfills two deliverables from the 2026-11-26 literature triage:
1. A **full-PDF verified theorem-level comparison** between Semplex's Čech-nerve and contextual-ring descent modules (`proofs/lean/CechNerveRingBridge.lean`, `proofs/lean/ContextualRingDescent.lean`, `proofs/lean/ObstructionExactSequence.lean`, `proofs/lean-mathlib/MeasurableDobrushinContraction.lean`) and Ho, Wu, & Raad (`arXiv:2611.30692v1`, *"Sheaf Semantics of Probabilistic Programs"*, POPL 2027, 52 pp.), across Levels A (local compatibility), B (Čech nerve), and C (algebraic ring operations & obstructions).
2. A **Global-Logic & Anti-Circularity Audit Matrix** modeled directly on the referee methodology applied to `arXiv:2611.34924` (separating *Solved*, *Avoided*, *Assumed*, and *Open* obligations so axiomatic choices are never stated as dynamical derivations).

---

## 1. Extracted Lean 4 Constructions (`proofs/lean/CechNerveRingBridge.lean`)

Verified declarations directly present in `proofs/lean/CechNerveRingBridge.lean` (`Cerp.CechNerveRingBridge` namespace, zero `Classical.choice`, zero `sorryAx`, zero Mathlib dependencies):
- **Bi-directional Contextual Equiv:** `contextualSystemToRing`, `ringToContextualSystem`, `contextualSystem_ring_roundtrip`, `ring_contextualSystem_roundtrip`, `contextualSystem_hallucination_separation`.
- **Canonical Covers & Simplicial Čech Nerve:** `Cover X`, `Cech0 C`, `Cech1 C`, `Cech2 C`, face maps `d1_0`, `d1_1`, `d2_0`, `d2_1`, `d2_2`, and `cech_simplicial_ids`.
- **Constructive Descent Without Axiom of Choice:** `SetDescentData C Y`, `restrictGlobal`, `SplitEffectiveCover X`, `reconstructGlobal`, `split_effective_descent_equiv`, `CechQuot C`, `cech_quotient_universal`, `nonSurjective_cover_loses_global_unity`.
- **Coalgebraic Dynamics & Overlap Gluing / $H^1$ Obstructions:**
  - `pullback_preserving_coalgebra_descends` (congruent local coalgebras descend cleanly to global transitions on $X$),
  - `non_congruent_dynamics_fails_descent` (non-congruent overlap transitions cannot descend),
  - `partition_of_unity_glues_overlaps` & `raw_overlap_double_counts` (chart weights `poWeight0`, `poWeight1` prevent double-counting overlap `1`),
  - `cech_specker_c4_obstruction` (distinct-triple emptiness vs coset-0 Specker $C_4$ cycle obstruction inside `Cech1`/`Cech2`, bridging `ObstructionExactSequence.lean`).

---

## 2. Primary-Source Extractions from `arXiv:2611.30692v1` (52 pp., Full PDF Verified)

- **Site & Category (`Def. 3.8–3.9`, `Def. 3.11–3.12`):** Works in `Sbp0`, the category of standard Borel probability spaces whose morphisms are measurable measure-preserving maps quotiented by almost-sure equality (`Hom_Sbp0((A, Sigma_A, P_A), (B, Sigma_B, P_B)) := Hom_Sbp / ~_{P_A}`), equipped with an **independent pullback structure `I`** (Simpson 2024, Def. 6.1).
- **Atomic Sheaf Topos (`Def. 3.12`, `Prop. 3.13`):** `P := Shat(Sbp0)` consists of presheaves `F : Sbp0^op -> Set` satisfying unique gluing along every single epimorphic extension `s : Omega' -> Omega` for `s`-invariant elements (`y · u = y · v` whenever `s u = s v`). Base types are interpreted via the sheaf of random variables `RV(A)(Omega) := {X : Omega -> A measurable} / ~_{P_Omega}`.
- **Strong Commutative Monad & Program Logic (`Def. 3.16`, `Thm. 1–4`):**
  - **Theorem 1:** The extension functor `G F(Omega) := colim_{f : Omega' -> Omega} F(Omega') / ~_Omega` forms a strong, affine commutative monad `(G, mu, eta, st)` on `Shat(C)`.
  - **Theorem 2:** `(G, new : 1 -> G(RV(R)))` (sampling fresh `Unif[0, 1]` via product `Omega x I`) forms a model of the $\nu$-calculus.
  - **Theorem 3 & Theorem 4:** Defines canonical `G`-algebra `Theta : G(Prop) -> Prop` (`Prop := 2`) and proves soundness of a higher-order probabilistic Hoare logic (`HRet`, `HConst`, `HCons`, `HComp`, `HFrame`, `HUnif`, `HCond`) with internal independence assertions `t_1 \perp\perp t_2` and `\perp\perp_m(t_1, ..., t_n)`.

---

## 3. Three-Level Comparison vs `arXiv:2611.30692v1` (9 Dimensions)

| Dimension | `CechNerveRingBridge.lean` + `ObstructionExactSequence.lean` + `MeasurableDobrushinContraction.lean` | `arXiv:2611.30692v1` (Ho, Wu, & Raad, POPL 2027) | Separation / Verdict |
|---|---|---|---|
| **1. Base Category / Site** | Effective cover `Cover X` on an ambient type `X` (Pure Lean 4), plus `[MeasurableSpace alpha]` (`MeasureTheory.Kernel` in Mathlib) | `Sbp0`: standard Borel probability spaces modulo a.s. equality with independent pullback structure `I` (Def. 3.8–3.9) | Different foundations: type-level causal covers & Markov kernels vs Borel sample-space site `Sbp0`. |
| **2. Sheaf / Presheaf Object** | `SetDescentData` / `ContextualRing` over sparse graph overlaps (`adjacent : Ctx -> Ctx -> Prop`) | `P := Shat(Sbp0)`: atomic sheaves via `s`-invariance over single extensions `s : Omega' -> Omega` (Def. 3.12) | **Different sheaf topology**: `2611.30692` uses atomic sheaves (single epimorphisms, no multi-patch cover nerve); Semplex uses sparse overlap graphs & `Cech0/1/2`. |
| **3. Morphisms** | `SignatureEquiv`, `TotalMarkovIso` (`totalIso_coCartesian_universal`), `RingModuleIso`, coalgebra homomorphisms | Almost-sure measurable maps in `Sbp0` and natural transformations in `Shat(Sbp0)` (`ite`-homomorphisms in `Alg(ITE)`) | Distinct: coCartesian coalgebraic transport vs higher-order `lambda_prob` denotational morphisms. |
| **4. Probability Measures** | Finite Markov (`FinDist`) / `MeasureTheory.Kernel` Jordan-decomposition TV contraction (`measurable_dobrushin_comp`) | Exact `Sbp0` measures + strong affine commutative extension monad `G` (`Thm. 1`) + `RV(A)` (`Prop. 3.13`) | `2611.30692` is strictly stronger for continuous PPLs (`unif`, `nu`-calculus); Semplex targets uniform TV contraction ceilings. |
| **5. Čech Nerve (Level B)** | Explicit `Cech0`, `Cech1`, `Cech2` and simplicial face identities `cech_simplicial_ids` mechanized in Pure Lean 4 | **Absent:** atomic sheaves replace multi-chart Čech nerves with single-arrow `s`-invariance (`Def. 3.11–3.12`) | **Clear structural separation at Level B:** explicit finite-degree Čech nerve is specific to Semplex. |
| **6. Algebraic Ring Structure (Level C)** | Bidirectional `ContextualSystem <-> ContextualRing`, `CycleOverlapBundle`, and weighted `poWeight0`/`poWeight1` overlap exactness | Cartesian closed topos `Shat(Sbp0)` + monadic metalanguage + Boolean internal subobject classifier `Prop = 2` | **Clear separation at Level C:** coalgebraic ring gluing & non-double-counting (`raw_overlap_double_counts`) are specific to Semplex. |
| **7. Global Sections / Choice** | `cech_quotient_universal` without `Classical.choice`; `split_effective_descent_equiv` when sectioned; failure witness `nonSurjective_cover_loses_global_unity` | Internal forcing semantics in `Shat(Sbp0)` (`Thm. 3–4`); `Sbp0` relies on standard Borel disintegration (`Prop. A.10`) | Choice-free Pure Lean quotient & explicit cover-collapse witness vs classical Polish/Borel disintegration. |
| **8. Obstruction Theory** | Constructive `non_congruent_dynamics_fails_descent`, `gluesByGauge_iff_transition_coboundary`, `cech_specker_c4_obstruction`, `hasMonolith_not_partialAnchorAdequate` | Programmatic Hoare falsification / freshness / non-definability of unrestricted `eta` outside `Alg(ITE)` | **Strongest Semplex novelty:** explicit `H^1` Čech cocycle & monolith partial-anchor impossibilities (`Q8` vs `C2^3`). |
| **9. External Grounding** | `contextualSystem_hallucination_separation` separates internal ring isomorphism (`RingModuleIso`) from grounded physical reference | Closed within internal logic of `Shat(Sbp0)` (no external physical grounding axis) | Semplex isolates external causal grounding vs internal coherence. |

**Verified Verdict (Full PDF):** `arXiv:2611.30692` MUST be cited as foundational prior art for sheaf-theoretic probabilistic semantics (atomic sheaves on `(Sbp0, I)`). However, it does **not** anticipate Semplex's `CechNerveRingBridge.lean` or `ObstructionExactSequence.lean` at **Level B** (explicit `Cech0/1/2` nerve over sparse context covers) or **Level C** (`ContextualSystem <-> ContextualRing` coalgebraic gluing, $H^1$ Specker $C_4$ coboundary obstructions, monolith partial-anchor impossibility, and internal-vs-grounded separation). Conversely, Semplex should **not** claim novelty on continuous sheaf probability domains (`Sbp0`, `G`, `RV`) without citing Simpson (2017/2024) and Ho–Wu–Raad (`2611.30692`).

---

## 4. Global-Logic & Anti-Circularity Audit Matrix (After `arXiv:2611.34924` Referee Protocol)

| Program Component / Obligation | Status | Exact Assessment & Non-Circularity Boundary |
|---|---|---|
| **Markov/Koopman algebraic identities (`wcOp_eq_zero_of_bijective`, Gibbs commute reduction)** | **Solved** (Lean / Mathlib) | Machine-checked identities linking $W_c + W_o$ to reversible group reduction; does not prove learners recover $W_c + W_o$. |
| **Čech overlap exactness & $C_4$ cycle obstruction (`CechNerveRingBridge.lean`)** | **Solved** (Pure Lean 4) | Choice-free quotient and finite Specker obstruction check out (`0 sorryAx`); does not establish full non-coskeletal $(\infty,1)$ topos stackification. |
| **Measurable Dobrushin contraction (`MeasurableDobrushinContraction.lean`)** | **Solved** (Mathlib) | Uniform `kernelDobrushinBound K c` holds over `[MeasurableSpace alpha]`; assumes bounded global coefficient `c < 1` rather than deriving Foster–Lyapunov drift. |
| **Group-locked / equivariant neural modules (`PROPOSED.md` §19–§22)** | **Avoided by Construction** | Homomorphism error $\approx 10^{-13}$ shows parameterizations preserve hard-coded group relations, not that unconstrained learners discover them. |
| **Unconstrained learner alignment with $W_c + W_o$ vs $W_o$ (`§11`, `Spike 99`, `Spike 100`)** | **Open / `NO_id` Unblock** | PR #12 random centered Grams reach `0.74` (`p95 = 0.82`) vs `0.84` GRU-MLP; PR #14 showed `0/312` Spike 81 `+id` automata separate at $\le 0.80$. WP-1 tests `+id` vs `NO_id` out-of-pool synthesis (`Spike 100`) prior to training. |
| **Global Master Principle synthesis (`four_results_bundle`)** | **Assumed if Over-Bundled -> Narrowed** | Conjoining four theorems with disjoint hypotheses does not establish a single dynamical equivalence; keep claims factored into verified lemmas + explicit counterexamples. |
