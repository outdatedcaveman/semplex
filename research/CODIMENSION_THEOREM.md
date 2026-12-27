# The finite-size codimension theorem for And/Or formulas

**Date:** 2026-12-27 · **Status:** proved. The core steps are machine-checked in Lean 4.12 (core library, no `sorry`, axioms `propext` and `Quot.sound` only): `proofs/lean/CodimensionTheorem.lean`. The distinct-count step is also formalised (`codim_upper`, `codim_upper_const`), so the whole upper bound and the lower-bound construction are machine-checked. The theorem is also cross-checked against the exhaustive counts of Spikes 274 and 278 (s ≤ 7, m = 2 and 3). · **Programme:** `research/COPY_FROBENIUS_PROGRAMME.md` (CF2), `research/OCCAM_CORRESPONDENCE.md`.

This is the first theorem of the programme. It turns the measured law "complexity is codimension" (P445, P449) into a proof, and it explains why the simple Lang–Weil constant failed (P449, H278.1).

## Setting

- **Formulas.** Plane binary trees whose internal nodes are ∧ or ∨ and whose leaves are literals. A literal is a relevant variable x₁, …, x_m or a fresh variable y₁, y₂, …, either plain or negated.
- **Computing f.** A formula φ computes f : {0,1}^m → {0,1} if φ(x, y) = f(x) for every assignment to all its variables.
- **Complexity L(f).** The least number of leaves of a formula over relevant literals only that computes f, with L(constant) := 0 (Kozik's convention).
- **Counts.** For s leaves and u available fresh variables, N_s(f; u) is the number of formulas with s leaves over x₁…x_m, y₁…y_u computing f.
  - Naming fresh variables canonically gives N_s(f; u) = Σ_i a_i(s, f) · 2^i · u(u−1)⋯(u−i+1), where a_i counts the canonical formulas with exactly i distinct fresh variables.
  - So deg_u N_s(f; u) = D_s(f) := max{ i : a_i(s, f) > 0 }, the largest number of distinct fresh variables in a formula with s leaves computing f.

## Theorem

For every f : {0,1}^m → {0,1} and every s ≥ L(f) + 2,

  **D_s(f) = s − 1 − L(f),** hence **deg_u N_s(f; u) = s − 1 − L(f).**

So the number of size-s programs for f grows as u^{s−1−L(f)} in the number of available inert variables. Within the u^{s−1} growth of all formulas that can use s − 1 distinct inert variables, f occupies **codimension L(f) + 1**, exactly and at every finite size. Kozik's theorem (2008) is the limit statement, for size → ∞ then k → ∞, p_k(f) ~ c_f k^{−(L(f)+1)}. The finite-size statement is not in the sources read for this programme (Kozik; Genitrini–Mailler 1507.08448); it may well be folklore.

## Two lemmas

**Lemma 1 (restriction).** Let φ compute f and let σ assign constants to some fresh variables. Simplify φ|σ by the rules c ∧ ψ → ψ or 0, and c ∨ ψ → ψ or 1 (identity or absorbing value of c).
- The result is either a constant or a formula whose leaves are a subset of the leaves of φ not assigned by σ.
- In both cases it computes f.

*Proof.* Each rule preserves the function. φ does not depend on fresh variables, so fixing any of them leaves the computed function f. ∎

**Lemma 2 (read-once formulas are non-constant).** A formula with at least one leaf, in which every variable occurs at most once, is not a constant function.

*Proof.* Induction on the tree. A leaf is a literal, which is non-constant. For ψ₁ ∘ ψ₂ (∘ ∈ {∧, ∨}) with disjoint variable sets and ψ₁, ψ₂ non-constant, choose an assignment making ψ₂ the identity value of ∘. Then ψ₁ ∘ ψ₂ equals ψ₁ under that assignment and still varies with ψ₁'s variables. ∎

## Proof of the theorem

Let φ have s leaves and compute f. Write F for its number of fresh leaves, R = s − F for its number of relevant leaves, and j ≤ F for its number of distinct fresh variables.

**Upper bound, f non-constant.**
- Assign all fresh variables arbitrarily and apply Lemma 1. The result computes the non-constant f, so it is a formula over at most R relevant leaves. Hence L(f) ≤ R = s − F.
  - If F > j, then L(f) ≤ s − j − 1, i.e. j ≤ s − 1 − L(f).
  - If F = j, every fresh variable occurs exactly once.
    - If j = 0, then j ≤ s − 1 − L(f) because s ≥ L(f) + 1.
    - If j ≥ 1, call a maximal subtree all of whose leaves are fresh a *fresh block*.
- φ is not itself a fresh block: otherwise φ would be read-once over fresh variables, hence non-constant in them (Lemma 2), contradicting that it computes f.
- Take a fresh block T with parent node p and sibling subtree S. By maximality, S contains a relevant leaf.
- T is read-once, so by Lemma 2 some assignment to T's variables makes T equal to the *absorbing* value of p (0 for ∧, 1 for ∨). Extend it arbitrarily to the other fresh variables; they are distinct from T's.
- By Lemma 1 the result computes the non-constant f, and all of S's leaves have been deleted. Hence L(f) ≤ R − 1 = s − j − 1.

In every case j ≤ s − 1 − L(f).

**Upper bound, f constant (L = 0).** If j = s, all s leaves are distinct fresh variables. φ is then read-once and non-constant (Lemma 2), so it cannot compute a constant. Hence j ≤ s − 1.

**Lower bound.** Let t = s − L(f) ≥ 2.
- The formula T_t = (((y₁ ∨ ¬y₁) ∨ y₂) ∨ ⋯) ∨ y_{t−1} has t leaves and t − 1 distinct fresh variables, and is identically 1. Its dual C_t is identically 0.
- For non-constant f with a minimal formula ψ (L(f) leaves), φ = ψ ∧ T_t has s leaves and s − 1 − L(f) fresh variables, and computes f.
- For f ≡ 1 take T_s; for f ≡ 0 take C_s.

So D_s(f) ≥ s − 1 − L(f). ∎

## Corollary: the anatomy of the leading coefficient

For non-constant f and s ≥ L(f) + 2, a formula attains the top degree j = s − 1 − L(f) exactly when one of two cases holds.
- If F ≥ j + 2, the proof gives L(f) ≤ s − F ≤ L(f) − 1, which is impossible. So F ∈ {j, j + 1}.

| Type | Fresh leaves | Relevant leaves | Typical example |
|---|---|---|---|
| **A** | F = j + 1: one fresh variable occurs twice, the rest once | R = L(f) | ψ ∧ ((y ∨ ¬y) ∨ …), a minimal formula with a tautology block |
| **B** | F = j: every fresh variable once | R = L(f) + 1 | x ∨ (x ∧ y): one extra relevant leaf absorbs a read-once fresh block |

The leading coefficient of N_s(f; u) is therefore #A(s, f) + #B(s, f).
- Type B is built on **near-minimal formulas with L(f) + 1 relevant leaves**, and on where their absorptions can occur.
- That is why the leading coefficient is not "number of minimal formulas × a universal shape factor". Spike 278 (P449, H278.1) refuted that form exactly: functions of equal L but different structure, e.g. AND₃-type versus AND-OR-type, admit different numbers of type-B absorptions.
- The refutation is now explained: Lang–Weil's "components" are two strata, minimal formulas plus tautologies (A) and near-minimal formulas plus absorptions (B).

## Cross-check against the data

- The theorem predicts every H274.1/H278.2 observation: 68 pairs at m = 2 and 470 at m = 3, all with deg = s − 1 − L. It was proved after those observations, so they are confirmations of the statement, not tests of it.
- The corollary's F ∈ {j, j + 1} is checked by an exhaustive Python enumeration for m = 2, s ≤ 5: `research/codimension_theorem_check.py`.

## Proposition: the exact type-A part of the leading coefficient

For non-constant f and s ≥ L(f) + 2, the number of canonical top-degree formulas of type A is

  **#A(s, f) = 4 · (2L(f) − 1) · #min(f) · τ(s − L(f)),**

where τ(t) is the number of canonical formulas with t leaves and t − 1 distinct fresh variables computing the constant 1. By duality, τ(t) is also the count for the constant 0. Measured: τ = 1, 6, 36, 224 for t = 2…5.

*Proof.*
- Let φ be of type A: R = L relevant leaves, F = j + 1 fresh leaves, exactly one fresh variable repeated. Under every assignment σ of the fresh variables, the restriction (Lemma 1) is a relevant-only formula computing f with at most L leaves. It therefore has exactly L leaves: no assignment deletes a relevant leaf.
- Any fresh block that is non-constant could be set to the absorbing value of its parent. Its sibling contains a relevant leaf by maximality, so that would delete it. Hence every fresh block is constant.
- A block containing no repeated variable is read-once, hence non-constant (Lemma 2). So there is exactly one fresh block, it contains the repeated variable and all j + 1 fresh leaves, and it is constantly equal to the identity value of its parent: a tautology under ∧, a contradiction under ∨.
- Removing it leaves a formula with L relevant leaves computing f, i.e. a minimal formula ψ.
- Conversely, any minimal ψ, any of its 2L − 1 subtrees h, either orientation, and either (∧, tautology) or (∨, contradiction) gives a distinct type-A formula. The block's fresh variables are numbered within the block, so canonical labels do not interact with the position.
- Hence #A = #min · (2L − 1) · 2 · (τ_∧ + τ_∨) = 4(2L − 1) · #min · τ. ∎

*Check.* `research/codimension_typeA_check.py` enumerates every top-degree formula for m = 2, s ≤ 5 and separates the two types: #A equals the formula in all 28 (s, f) cases. Examples:
- f = x̄₂ (L = 1), s = 5: #A = 144, #B = 160, leading coefficient 304.
- AND-type (L = 2), s = 5: #A = 144, #B = 320, leading coefficient 464.

**Consequence.**
- The leading coefficient is lead = 4(2L − 1) · #min(f) · τ(s − L) + #B(s, f).
- Only the type-B part carries structure beyond the number of minimal formulas. It is built on near-minimal formulas (L + 1 relevant leaves) and their absorptions, and it is what broke the simple Lang–Weil form in Spike 278.
- On the m = 2 data, #B appears to factor as #B(L + 2, f) × g(s − L) with g = 1, 4, 20. That pattern is untested beyond s ≤ 5 and is an open lead.

## Theorem 2: the exact leading coefficient

For non-constant f and s ≥ L(f) + 2, write L = L(f), j = s − 1 − L and t = s − L. The canonical leading coefficient a_j(s, f) of N_s(f; u), whose u^j-coefficient is 2^j·a_j, equals

  **a_j(s, f) = 4(2L − 1) · #min(f) · τ(t) + N₁(f) · 2^j Cat(j) + N₂(f) · 2^j C(2j, j),**

where:
- τ(t) = 2^{t−2} · 3/(2t − 1) · C(2t − 1, t − 2), i.e. 1, 6, 36, 224, 1440, 9504, …: the number of canonical tautology blocks with t leaves and t − 1 distinct fresh variables;
- Cat(j) is the j-th Catalan number;
- N₁(f) (respectively N₂(f)) is the number of pairs (ψ′, ℓ): ψ′ a formula over relevant literals with L + 1 leaves computing f, and ℓ a leaf of ψ′ such that **exactly one** (respectively **both**) of ψ′[ℓ := 0] ≡ f and ψ′[ℓ := 1] ≡ f holds.

So the "number of top-dimensional components" of the program variety is a closed expression in three combinatorial invariants of f:
- its minimal formulas;
- its once-redundant leaves in near-minimal formulas;
- its fully redundant leaves in near-minimal formulas.

### Proof

**Type A** is the Proposition above, which gives the first term.

**Type B: the caterpillar structure.** Let φ be of type B: L + 1 relevant leaves, j fresh leaves on pairwise distinct variables. Its maximal fresh blocks are read-once, hence non-constant (Lemma 2).
1. Setting every block to its parent's identity value yields a formula ψ′ with L + 1 relevant leaves computing f.
2. Setting one block T to its absorbing value, and the others to identity, deletes the relevant leaves of T's sibling S. It may also delete more, through constant propagation. The result computes the non-constant f, so it keeps at least L leaves. Hence S has exactly one relevant leaf ℓ_T and propagation deletes nothing else.
3. If two blocks had different leaves ℓ_T ≠ ℓ_T′, they lie in disjoint parts, so their variables are independent. Setting both absorbing would leave at most L − 1 leaves, which is impossible.
4. So all blocks hang on one leaf ℓ, along the path from ℓ upward. They form a *caterpillar* D = ((ℓ ∘₁ T₁) ∘₂ T₂ ⋯) ∘_k T_k, with a gate, an orientation and a read-once block at each step, and φ = ψ′[ℓ := D].

**Type B: which gates are allowed.**
- Under assignments of its fresh variables, D evaluates to ℓ, to 0 (possible iff some step gate is ∧) or to 1 (possible iff some step gate is ∨).
- φ computes f iff every reachable value v satisfies ψ′[ℓ := v] ≡ f.
- So ∧ steps are allowed iff ψ′[ℓ := 0] ≡ f, and ∨ steps iff ψ′[ℓ := 1] ≡ f.
- (ψ′, ℓ, D) is recovered uniquely from φ, so type-B formulas correspond bijectively to such triples.
- All fresh literals are first occurrences, so the canonical labelling is unique.

**Type B: counting.**
- Read-once blocks with n leaves number c(n) = Cat(n − 1) · 2^{n−1}, with generating function C(x) = (1 − √(1 − 8x))/4.
- With g allowed gates per step, caterpillars with j fresh leaves have generating function Σ_k (2g·C(x))^k. For g = 1 this is 2/(1 + √(1 − 8x)) − 1, whose coefficients are 2^j Cat(j). For g = 2 it is 1/√(1 − 8x) − 1, whose coefficients are 2^j C(2j, j).

**τ (proof sketch).** A canonical tautology with t leaves and t − 1 distinct fresh variables repeats exactly one variable y, once positive and once negative. Every restriction of the other variables must leave the tautology y ∨ ¬y or the constant 1. The y-free blocks therefore attach as ∨-caterpillars to the three nodes of y ∨ ¬y.
- An ∧-step at a y-leaf could delete it.
- An ∧-step at the root leaves a non-constant block.

So the generating function is (Σ_j 2^j Cat(j) x^j)³ = (2/(1 + √(1 − 8x)))³. Its coefficients are 2^n · 3/(2n + 3) · C(2n + 3, n) with n = t − 2. ∎

### Verification

`research/codimension_lead_formula_check.py` computes N₁ and N₂ by enumerating all near-minimal formulas. It compares the predicted a_j(s, f) with the exhaustive C counts of Spikes 274 (m = 2) and 278 (m = 3).

**514 of 514 (s, f) pairs match exactly**: 56 at m = 2 and 458 at m = 3, every non-constant f with L(f) + 2 ≤ s ≤ 7. The closed form of τ reproduces the measured τ(2…7) = 1, 6, 36, 224, 1440, 9504.

### Asymptotic reading

- As s → ∞ with f fixed, Cat(j) grows like 4^j j^{−3/2}, while C(2j, j) and τ grow like 4^j j^{−1/2} and 8^t t^{−3/2} respectively.
- So, up to the power of j, fully redundant leaves (N₂) and tautology insertions (type A) dominate.
- This is the finite-size anatomy behind Kozik's constant c_f.

## Machine-checked statements (`proofs/lean/CodimensionTheorem.lean`)

| Lean theorem | Statement |
|---|---|
| `Fm.restriction_bound` | φ computes a non-constant f ⇒ some relevant-only ψ computes f with leaves(ψ) ≤ rl(φ). So L(f) ≤ s − F. |
| `Fm.fresh_block_bound` | Additionally fresh-linear (`Lin`: no fresh variable twice) with ≥ 1 fresh leaf ⇒ leaves(ψ) + 1 ≤ rl(φ). So L(f) ≤ s − F − 1. |
| `Fm.linear_allfresh_not_const` | A fresh-linear formula with no relevant leaves computes no constant: the constant case. |
| `Fm.codim_upper` | φ computes a non-constant f and has ≥ 1 distinct fresh variable ⇒ some relevant-only ψ computes f with leaves(ψ) + dc(φ) + 1 ≤ leaves(φ). |
| `Fm.codim_upper_const` | A formula computing a constant has dc(φ) + 1 ≤ leaves(φ). |
| `Fm.lower_bound` | ψ ∧ taut(k) computes what ψ computes, has leaves(ψ) + k + 2 leaves, and uses fresh variables 0…k. |

Built with `lake build CodimensionTheorem` in `proofs/lean/`. The axiom report is in `proofs/lean/CHECK_LOG.txt`.

## What it does not cover

- **∧/⊕ formulas.** ⊕ has no absorbing value, so the fresh-block step fails.
  - Worse, **the upper bound itself fails below the threshold.** In ∧/⊕, inert variables can buy negations: (y ⊕ ¬y) ⊕ ψ = ¬ψ.
    - Example: NAND has L_⊕ = 3, yet (y ⊕ ¬y) ⊕ (x₁ ∧ x₂) computes it with 4 leaves and 1 inert variable. That gives degree 1 at s = L + 1, where the ∧/∨ bound gives 0. Seen in the frozen Spike 286 counts for all four OR-type functions.
    - At s ≥ L_⊕ + 2 the law holds again in all 56 non-constant m = 2 cases.
  - Prediction for m ≥ 3: the ∧/⊕ law should fail even at s ≥ L_⊕ + 2 for functions whose negation is expensive, i.e. where free negation saves ≥ 2 relevant leaves. Confirmed exactly by Spike 288 (P463).
  - **Gadget-law conjecture (2026-12-27).** Leaves are literals. A negation gadget (y ⊕ ¬y) ⊕ · costs 2 leaves and carries 1 inert variable. A padding block · ⊕ (y ∧ ¬y ∧ z₁ ∧ … ∧ z_r) of p = r + 2 leaves carries p − 1 (an identically-0 or identically-1 ∧/⊕ formula of p literals has at most p − 1 distinct variables, because read-once ∧/⊕ formulas are never constant; machine-checked as `ro_nonconst` / `const_not_ro` in `proofs/lean/XorReadOnce.lean`). Using k gadgets on a formula of L_k relevant leaves (L_k = least size with at most k negations) and one padding block gives
    deg_u N_s(f) = max_k [k + max(0, s − L_k − 2k − 1)], with p = s − L_k − 2k ∈ {0} ∪ [2, ∞);
    for large s this is s − 1 − min_k (L_k(f) + k).
    - It reproduces P462 (NAND at s = 4: k = 1, L₁ = 2, degree 1) and P463 (failure iff L_⊕ − L₁ ≥ 2).
    - Its untested prediction: functions with L_⊕ − L₂ ≥ 3 need two gadgets, first visible at s ≥ L₂ + 4.
  - **Theorem 9 (proved on paper, 2026-12-27): the ∧/⊕ degree is determined to within one.** Let L_k(f) be the least number of relevant literal leaves in an ∧/⊕ formula computing f with at most k NOT gates, and μ(f) = min_k (L_k(f) + k). Then every ∧/⊕ formula of size s computing f has at most **s − μ(f)** distinct inert variables. The gadget-plus-padding construction gives at least max_k [k + max(0, s − L_k − 2k − 1)] (over k with s ≥ L_k + 2k), which equals s − 1 − μ(f) for large s. So s − 1 − μ ≤ deg_u N_s(f) ≤ s − μ.
    *Proof of the upper bound.*
    - Let φ have s leaves and d distinct inert variables. Let occ_v be the number of occurrences of inert variable v, with pos_v positive and neg_v negative.
    - Restrict each v to the value that makes its *minority* polarity true. Then at most min(pos_v, neg_v) ≤ ⌊occ_v/2⌋ leaves of v evaluate to 1.
    - Replace every maximal subtree that is constant under this restriction by its constant. Every inert leaf lies in one.
    - A maximal constant subtree under an ∧ must be 1 (a 0 would make its parent constant) and is dropped. Under a ⊕, a 0 is dropped and a 1 becomes a NOT on its sibling; let k be the number of such *events*.
    - What survives is an ∧/⊕ formula with k NOT gates on r relevant leaves computing f, so r ≥ L_k(f). (If f is constant the bound is trivial.)
    - Each event subtree either contains an inert leaf evaluating to 1 (type A), or it does not (type B). Type A events are disjoint, so k_A ≤ Σ_v ⌊occ_v/2⌋.
    - A type B event's inert leaves are all 0. Simplifying them leaves a constant-free formula over relevant literals that is identically 1, so it is not read-once (machine-checked: `XorRO.const_not_ro`). Hence it has ≥ 2 relevant leaves.
    - So the removed leaves number s − r ≥ Σ_v occ_v + 2k_B ≥ Σ_v (⌈occ_v/2⌉ + ⌊occ_v/2⌋) + 2k_B ≥ d + k_A + 2k_B ≥ d + k.
    - Hence d ≤ s − r − k ≤ s − L_k − k ≤ s − μ(f). ∎
    - **Theorem 10 (proved on paper, 2026-12-27): the exact ∧/⊕ gadget law.** For every non-constant f and every s with N_s(f) ≠ 0,
      **deg_u N_s(f) = max over k with s ≥ L_k(f) + 2k of [k + max(0, s − L_k(f) − 2k − 1)].**
      For large s this is s − 1 − μ(f). The value equals all 1,108 exhaustive cases (Spike 299, P478).
    *Lower bound (constructions).*
    - Take a formula with L_k relevant leaves and k′ ≤ k NOT gates.
    - Replace each NOT gate ¬ψ by (y ⊕ ¬y) ⊕ ψ: 2 leaves and 1 fresh inert variable each.
    - Add k − k′ zero-pads ψ ⊕ (y ∧ ¬y): also 2 leaves and 1 fresh variable, function unchanged.
    - Spend the remaining p = s − L_k − 2k leaves on one zero block ⊕ (z ∧ ¬z ∧ z₁ ∧ … ∧ z_{p−2}) with p − 1 fresh variables if p ≥ 2, or on duplicating a relevant leaf x ↦ x ∧ x if p = 1.
    *Upper bound.* Fix φ with s leaves and d distinct inert variables. Call a restriction *admissible* if every inert variable gets the value making its minority polarity true (ties free). For an admissible ρ with k events and r surviving relevant leaves, Theorem 9's chain gives E := s − r ≥ d + k and E ≥ 2k, with r ≥ L_k. Call ρ *tight* if E = d + k.
    1. **If d ≤ k**, the k-term of the formula is at least k ≥ d, and k is feasible because s = r + E ≥ L_k + 2k.
    2. **If some admissible ρ is non-tight**, then d ≤ E − k − 1 ≤ s − L_k − k − 1 ≤ k + max(0, s − L_k − 2k − 1).
    3. **Otherwise every admissible ρ is tight and d > k.** Then the following holds.
       - Tightness forces: k_B = 0; no relevant leaf is removed; every occ_v ≤ 2, each doubled variable having one occurrence of each polarity; and each of the k = #doubled true leaves lies alone in its own event.
       - Hence every maximal constant block lies under a ⊕ and is either an *event* (value 1, exactly one true leaf) or a *zero-block* (all leaves false). A block under an ∧ would be 1 and contain a true leaf outside an event.
       - Since d > #doubled, some inert variable y occurs once. Let B be its block and σ its non-constant sibling, which contains a relevant leaf.
    4. **B depends on y as a function of its own variables.**
       - In a zero-block every variable occurs once (a second leaf of a doubled variable would be true), so B is read-once, and a read-once ∧/⊕ formula depends on each of its variables.
       - In an event, all leaves except the true leaf ℓ* are false. B = 1 then forces ℓ*'s path to B's root to cross only ⊕ nodes, since an ∧ node on it would have an all-false, hence zero, sibling. So ℓ* is in no ∧-sibling of y's path.
       - Those ∧-siblings therefore contain at most one leaf of each variable. They are read-once over disjoint variables, and their product is not identically 0. So B = α ⊕ y·β with β ≢ 0.
    5. **Flip.**
       - Pick an assignment τ of B's variables under which flipping y toggles B. Let ρ′ be ρ with every doubled variable set as in τ; ρ′ is admissible.
       - If ρ′ is non-tight, case 2 applies. If ρ′ is tight, σ stays non-constant (a removed relevant leaf would break tightness), so B is still a maximal block under a ⊕.
       - Changing only B's once-occurring variables (which occur nowhere else) from their ρ′-values toward τ (and y if needed) toggles B and nothing else.
       - The surviving formula F′ of ρ′ therefore satisfies F′[σ] ≡ F′[¬σ]. With F′ = A ⊕ σC (σ occurs once), this means C ≡ 0, so σ := 0 still computes f. That deletes ≥ 1 relevant leaf without adding NOT gates, so L_{k′} ≤ r′ − 1.
       - With E′ ≥ d + k′: d ≤ s − r′ − k′ ≤ s − L_{k′} − k′ − 1 ≤ k′ + max(0, s − L_{k′} − 2k′ − 1), and k′ is feasible.
    In every case d is at most the formula's value. ∎
    *Status.* Paper proof; the read-once lemma it rests on is machine-checked (`proofs/lean/XorReadOnce.lean`). With Theorem 2 / P458 for ∧/∨, both formula bases now have exact codimension laws: deg_u N_s = s − 1 − L(f) for ∧/∨, and s − 1 − μ(f) (large s) for ∧/⊕, μ = min_k (L_k + k) being "relevant leaves plus negations bought".
  - **Why the ∧/∨ proof does not transfer.** (y ∧ x) ⊕ ((y ∧ x) ⊕ x) = x absorbs an inert variable with no constant subformula, so collapsing constant subtrees, the analogue of the fresh-block step, cannot bound the degree. An upper-bound proof needs a cancellation-aware restriction argument.
  - Original note: Spike 286 found the same degree law empirically for non-constant f, and a different one for constants. A proof needs another argument.
- **Circuits (DAGs).** Sharing changes the leaf economy.
- **The constants c_f.** The corollary describes the leading coefficient; it does not compute it.
