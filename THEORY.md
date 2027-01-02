# Protocol-Frame Theory: a formal core for canonical epistemology

**Status:** v0.2, 2026-11-11. Every theorem marked **[Lean]** is machine-checked in `proofs/lean/Theory.lean` (Lean 4.12.0, core library, no `sorry`). Its axiom audit is in `proofs/lean/THEORY_CHECK_LOG.txt`: at most propext, Quot.sound and Classical.choice. Theorems marked **[paper]** have informal proofs only.

## 1. Thesis

The charter's layers keep asking the same question with different nouns:

| Layer | Question |
|---|---|
| G | When are two programs "the same"? |
| H | Which features does a task need? |
| §3.4 | Which ontologies can evidence tell apart? |
| §8.7 | Which experiment should we run next? |
| §10 | When may we answer at all? |

Seven spikes produced working instances of each. **This theory claims they are one structure.**

> **Canonical epistemology is the study of the antitone Galois connection between *observational power* (sets of protocols) and *indistinguishability* (equivalence relations on hypotheses).**
>
> - Canonical semantic objects are equivalence classes relative to a declared power.
> - Sufficiency, identifiability, experiment design and test design are the *same* hitting-set problem on one conflict hypergraph.
> - Honest abstention is exactly non-determinacy.
> - Ontological commitments beyond the determinacy frontier can be warranted only *conditionally*.

## 2. Definitions

A **protocol frame** is (H, P, obs) with obs : P → H → O.
- **H** holds hypotheses: worlds, systems, inputs, processes, causal models.
- **P** holds protocols: variables, measurements, interventions, test contexts.
- **obs p h** is what protocol p reveals about h.

An **observational power** is a set Ω ⊆ P. For a candidate set S ⊆ H and a query q : H → A:

| Notion | Definition |
|---|---|
| **Indistinguishable** | h ≡_Ω h′ ⇔ ∀p∈Ω, obs p h = obs p h′ |
| **Ω determines q on S** | ∀h,h′∈S, h ≡_Ω h′ ⇒ q h = q h′ |
| **Conflict set** of a relevant pair (q h ≠ q h′) | D(h,h′) = {p : obs p h ≠ obs p h′} |
| **Decisive protocol** | p alone separates some relevant pair, i.e. D(h,h′) = {p} |
| **Survivors** given truth h⋆ | {h ∈ S : h ≡_Ω h⋆} |

**How each spike instantiates the frame:**

| Spike | H | P | obs | q |
|---|---|---|---|---|
| 01 (sufficiency) | inputs in the care set | variables | the variable's value | the task function |
| 02/02b (inquiry) | candidate causal models | observe/do protocols | predicted distribution | causal or ontological query |
| 05 (testing) | processes | test contexts | "can deadlock with this test?" | which process it is |
| 01/03 (programs) | programs | inputs | output | the program's function |

## 3. Results

### 3.1 The connection

**Theorem 1, antitonicity [Lean `indist_antitone`, `determines_mono`].** If Ω ⊆ Ω′, then ≡_Ω′ ⊆ ≡_Ω, and whatever Ω determines, Ω′ determines.

**Theorem 2, Galois connection [Lean `galois`].** For any relation R on H: R ⊆ ≡_Ω ⇔ Ω ⊆ Blind(R), where Blind(R) is the set of protocols constant on R-related pairs.
- *Reading:* what you can observe and what you cannot distinguish determine each other.
- *Consequence:* each charter "equivalence relation indexed by protocol" (Layer F, §5.2) is the image of an observational power under this connection.
- *Spike 05:* bisimulation, completed-trace and trace equivalence are the images of three test families.

**Theorem 10, canonicity [Lean `canonical_factorization`].** A query is knowable under Ω (determined on all of H) iff it factors through the **Ω-profile** h ↦ (p ↦ obs p h).
- The profile is the canonical semantic object S_Ω = H/≡_Ω that the charter's Layer G asks for, *relative to Ω*.
- Every knowable query is a function of it, and nothing else is knowable.
- This makes precise the charter's claim that canonicity is protocol-relative (Spike 01 F1: the ROBDD is canonical only for a declared variable order, i.e. a declared Ω-encoding).

### 3.2 The duality: representation = inquiry = testing

**Theorem 3, discernibility duality [Lean `duality`].** Ω determines q on S iff Ω hits every conflict set D(h,h′) of a relevant pair.

*Contribution.* For P = variables this is the rough-set discernibility characterization of reducts (Skowron & Rauszer 1992; `charter/BIBLIOGRAPHY.md`). The frame-level statement says **the same theorem** governs:
- choosing features (what to *look at*),
- choosing experiments (what to *do*),
- choosing test suites (how to *probe*).

So Spike 01's sufficiency machinery and Spike 02's experiment selection are one algorithm on one hypergraph. We are not aware of this three-way identification in the literature; it should be checked against the experimental-design and testing-equivalence literatures before any formal claim of priority.

**Theorem 5, realizability [Lean `realizable`].** Every family of sets is the conflict hypergraph of some frame and query. Choosing a minimum determining set, whether of features, experiments or tests, is therefore **exactly** the minimum hitting-set problem in full generality. It inherits that problem's NP-hardness (Karp; *to verify*) and its approximation theory. No method can do better in general: any efficient general planner would solve hitting set.

### 3.3 Existence and uniqueness of minimal representations

**Theorem 4, least determining set [Lean `least_iff`, `decisive_necessary`].** A least determining set exists iff the decisive protocols determine q, and then it *equals* the set of decisive protocols. Every determining set contains every decisive protocol.
- *Precedent:* in rough-set theory, "the reduct is unique iff the core is a reduct", with the core given by the singleton entries of the discernibility matrix. Theorem 4 generalizes this to arbitrary frames, answer types and infinite protocol sets.
- *Reading:* a canonical minimal representation, experiment plan or test suite exists exactly when every relevant distinction can be made by some individually indispensable protocol.

**Theorem 11, finitary uniqueness [Lean `finitary_least`].** If q depends on only finitely many coordinates (binary signals observed coordinate-wise), every relevant pair is separated by a decisive coordinate. By Theorem 4, the decisive coordinates form the unique minimal sufficient set. This is Spike 01's full-domain proposition, now proved for any answer type.

**Theorem 9, non-existence [Lean `no_minimal_representation`].** For infinite binary signals and the tail query "the signal is eventually always on":
- full observational power determines the query;
- no coordinate is decisive;
- *every* determining set remains determining after removing any one protocol.

**No minimal sufficient representation exists.**
- *Reading:* Theorems 9 and 11 form a **dichotomy**. Finite dependence yields a canonical minimal representation; asymptotic (tail) properties can have none.
- *Charter impact:* Layer H ("multiple incomparable minimal representations may exist; the theory must allow them") understated the situation. **Existence itself can fail**, and it does so for exactly the long-run properties (limits, stability, eventual behavior) that empirical science often cares about. A theory of task-relative abstraction needs a notion of *approximately* minimal or *limit* representation for such queries. → Conjecture C2.

### 3.4 Inquiry and abstention

**Theorem 6, gated inquiry [Lean `gated_sound`, `gated_complete`, `no_flip`, `closed_world_necessary`].** For an agent that answers q only when all survivors agree:
- **(a) sound:** if the truth is among the candidates, every answer is true;
- **(b) complete:** if Ω determines q, it always answers;
- **(c) no flip:** with exact observations, gaining protocols never changes a given answer; it only resolves abstentions;
- **(d) necessity:** without the closed-world premise, (a) fails. There is an explicit counterexample.

*Relation to the experiments.* Spike 02's zero wrong answers among 540 (truth among candidates) is the empirical shadow of (a). Its 105 wrong-but-labeled answers when the truth was removed are the shadow of (d). By (c), every retraction the Spike 02 ledger ever performs must be caused by a failed closed world or by statistical error, never by learning *more* in the exact regime. **This gives a diagnostic: a retraction is evidence against a premise.**

**Theorem 7, underdetermination [Lean `underdetermination`].** If two candidates are Ω-indistinguishable but disagree on q, then every procedure using only Ω-observations is wrong on one of them.

*The ontological conditionality principle.* Spike 02 F4 observed that "a hidden entity exists" never rose above CONJECTURE. Theorems 6d and 7 explain why. Any ontological commitment that is not Ω-determined on the candidate set can be warranted only conditionally on a premise that selects among indistinguishable candidates (closed world, parsimony, faithfulness), and the warrant must name that premise. What *is* Ω-determined, such as the directly measured effects in Spike 02 F5, holds for every survivor and needs no such premise.

**The empirically secure part of an ontology is its Ω-profile.** The rest is model-relative, and the theory says exactly which premise each further commitment rests on.

*Correction (2026-11-11).* An earlier version called this a structural-realist reading. It is weaker than that. By Newman's objection to structural realism (see the Stanford Encyclopedia entry, in the charter's own reference list), a purely structural claim about unobservables reduces to its observational consequences plus a cardinality claim. Our statement is therefore empirical adequacy relative to Ω, which is Theorem 7 restated; it gives no support to realism about structure. Likewise, when a prediction fails, the data do not determine which named premise to retract (Duhem); our retraction rules encode a policy.

### 3.5 The warrant calculus

**Theorem 8, weakest-link is optimal [Lean `join_is_greatest_lower_bound`, `stronger_refl`, `stronger_trans`].**
- *Setup:* warrants are (method basis, trusted base, conditions). Methods and trusted components each carry their own preorder (strength, trustworthiness). Warrants are ordered "each link of the stronger dominates some link of the weaker; no extra conditions".
- *Result:* the combination rule the ledger uses (union of everything) is the **greatest lower bound** of the supports.
- *Reading:* no rule that avoids overstating can give a derived claim a stronger warrant. The ledger's rule is safe and also the most generous safe rule.
- *Generalization:* the theorem is stated over arbitrary component preorders, so it also answers Spike 06 F3. Lean-kernel trust and Python-kernel trust can now be *ordered* by declaring a trust preorder; set inclusion is just the degenerate case.

### 3.6 Learning rules as observational powers

A learning rule is also an observer. For one layer, fix what its update may depend on (a set Ω of variables) and the symmetry group G the layer's units have. The **dictionary** D(Ω, G, K) is the set of G-invariant monomials of the variables in Ω up to order K; a rule is a weighted sum of them, followed by gradient. Spike 10b enumerates these dictionaries by code.

**Theorem 12, task-blindness [Lean `task_blind`].** If a block of parameters is updated by a rule that observes only that block (and task-independent inputs), then after any number of steps the block is the same for every task.
- *Reading:* a layer whose rule cannot observe the task carries no information about the task. Everything task-specific must be done downstream. This is the learning-rule analogue of Theorem 7: no procedure can depend on what it cannot observe.
- *Instance:* power A = {own input, weights, output}. Confirmed numerically for the full order-4 dictionary.

**Proposition 13, backpropagation is one monomial [numerical check to 10⁻⁵; exact by the chain rule].** With Ω = {X, W, Y, E, V} (own layer, broadcast error, downstream weights), the order-3 monomial E·(V·Y) has first-layer gradient E·V·(1−Y²)·Xᵀ, the backpropagated gradient. It is absent from every dictionary that omits V.

**Proposition 14, the symmetry gap [paper proof].** Let the hidden index have signed-permutation symmetry (flip unit j: Y_j, row j of W and V_j change sign). Every monomial in which each hidden index occurs an even number of times is invariant under such a flip. The error-broadcast term E·Σ_j Y_j is not. Hence it lies outside the orthogonal (trace-monomial) and signed-permutation dictionaries at every order, and inside the permutation dictionary at order 2.
- *Reading:* which rules are expressible depends on the symmetry group assumed, and trace monomials assume more symmetry than a network with an elementwise activation has. A comprehensive dictionary must be built from the layer's actual symmetry group.
- *Evidence:* that single term fits 96% of the 4-input tasks (Spike 10b).

**Empirical law (Spike 10b, not a theorem).** Among rules that fit, the function chosen on an underspecified task does not depend on the rule: backpropagation, feedback alignment and error broadcast pick a table-cheapest completion at the same rates, and random fitting networks do so at nearly the same rate.

This suggests a division of labour, stated as conjecture C6 below: **observational power decides which tasks a rule can learn; the parameter-to-function map decides which function it learns.**

### 3.7 Task symmetry and the choice of mechanism

Let G_g be the group of input permutations and input negations σ with g∘σ ∈ {g, ¬g}.

**Theorem 15, equivariance of mechanism choice [paper proof; a discrete version is proved in Lean, P160].** For the networks of Spikes 09–14 (inputs in {−1,+1}, i.i.d. symmetric Gaussian initialization of first-layer weights and biases, symmetric output weights, cross-entropy, full-batch GD or AdamW with decoupled weight decay), the probability that training on g yields a core whose minimal circuit is I equals the probability that it yields σ·I, for every σ ∈ G_g.
- *Proof.* σ acts on parameters linearly: an input permutation permutes the columns of W1, an input negation flips the sign of one column, and output negation (when g∘σ = ¬g) flips W2 and b2. (i) The initialization law is invariant under this action. (ii) The loss on g at θ equals the loss on g at σθ. (iii) GD, AdamW's moment estimates, the elementwise normalization and weight decay all commute with coordinate permutations and sign flips. So the trajectory from σθ₀ is σ applied to the trajectory from θ₀. (iv) The readout (threshold functions up to complement, units ordered by |output weight|) is equivariant. ∎
- *Reading:* every law of mechanism selection is a law about G_g-orbits. Spike 14 H14.1 confirms it numerically: within-orbit variance equals a multinomial null.

**Empirical law: the Curie bias (Spikes 12–14; pre-registered and replicated in Spike 14 on fresh seeds and unseen elements).** Orbit mass ∝ |orbit|^β with β between −2.3 and −5.7, under both optimizers and at widths 8 and 128. Training concentrates on mechanisms that keep a large subgroup of the task's symmetry. The bias is not explained by agreement with the target, and a parameter-free predictor based on it gains 1.25–1.67 bits per run. It also holds one level up: among the cheapest completions of a partial task, training picks a more symmetric function in 77% of cases.

This is the opposite of what an entropy or volume argument predicts (β ≥ 1). The ensemble is exactly symmetric (Theorem 15), and each run breaks the symmetry as little as it can.

### 3.8 The selection law as a semiring measure (empirical; after Baril, Couceiro & Lagerkvist 2026)

Baril et al. (arXiv:2512.03916) give a calculus for solution sets: join/union expressions, measures μ_M(F) = Σ_{f∈F} Π_s M[s, f(s)], and the ∆-product D∆A, which evaluates an A-measure on the *minimum-cost* solutions of a cost dioid D. In this language the empirical mechanism-selection law of Spikes 09–19 reads:

> **P(circuit I | task g) = normalized (R_min ∆ R≥0)-measure over the task's solution set,** with unit matrix M[u, t] = Ω(t)^γ · exp(λ·agree(t, g)).

- The *cost* coordinate (R_min) is the atlas's neuron count; training first selects minimum cost.
- The *weight* coordinate is a product over units; pairing is independent (Spike 17).
- The two parameters are *universal* across tasks: fitted on 64 elements, the law gains 1.6–1.7 bits/run on 64 unseen ones (Spike 19).

Status: EMPIRICAL (pre-registered transfer test H19.7 held; the two-parameter form is post hoc). The Curie bias (§3.7) is a consequence, since Ω and agreement are larger for symmetric units. The law reaches about 60% of the per-element ceiling.

**Refinement (Spike 20, pre-registered).**
1. The tilt variable is better stated as *mutual information* I(t; g) than agreement: 1.93 bits/run held out, about 70% of the ceiling.
2. λ is a constant (≈ 10.5 in agreement units) across optimizer, weight decay, horizon and width for tanh networks; C9's "temperature" reading is refuted.
3. ReLU networks and selection-only training have no tilt; their choice follows prior volume (γ ≈ 1).

So: **volume decides what is available; tanh gradient training adds an information tilt.**

## 4. Map: charter ↔ theory ↔ evidence

| Charter | Theory | Machine-checked | Empirical instance |
|---|---|---|---|
| Layer F (protocol-indexed equivalence) | Thm 1, 2 | yes | S05 hierarchy; S01 care sets |
| Layer G (canonical objects) | Thm 10 | yes | S01 ROBDD (order = Ω-encoding); S05 quotient |
| Layer H (task sufficiency) | Thm 3, 4, 9, 11 | yes | S01 F4; S02 F6 |
| §3.4 ontology revision, identifiability | Thm 7 | yes | S02 F1, F4; S02b F2 |
| §8.7 experiment selection | Thm 3, 5 | yes | S02 EIG chose do(A); S02b do(S2) |
| §10 honest labels | Thm 6, 8 | yes | S02 zero confident errors; S04 warrants |
| §7.5 small trusted checker | Cerp.lean `decideEquiv_correct`, `checkAll_sound`; Bounds.lean | yes | S03, S06, S08b |
| Layer K (how methods improve) | Thm 12, Prop 13–14 | Thm 12 yes | S10b |

## 5. Conjectures and open problems (the bold part)

- **C1, statistical lift (CONJECTURE, unchanged).** Replace exact ≡_Ω with "not separable at level α from n samples". *Conjecture:* duality and gated soundness survive with error probability controlled by the per-test α summed along the conflict hypergraph's hitting structure; the sample complexity of determining q is governed by the weakest edge of a minimum hitting set. *Status after Gemini's work (P139):* the Lean lemmas filed under C1 do not touch probability. `statistical_gated_sound` is modus ponens and `union_bound_sum` bounds a sum of naturals. They are scaffolding for a future proof, not the lift. Spike 39 (exploratory, not pre-registered) measured 0/48 truth rejections down to `n_per = 200`, which is consistent with the conjecture.
- **C2, limit representations (PROVED for stabilized slices and the metric limit; Lean, P135, P139).** For tail queries (Thm 9), `EpsDetermines` is monotone (`eps_determines_mono`); on `N`-stabilized signals `EventuallyOn` is determined by finite prefixes (`prefix_determines_stabilized`); and a sequence of protocol sets achieving every tolerance determines q in the union limit (`metric_eps_limit_determines`). The general existence of minimal ε-determining sets with a well-behaved limit is still open.
- **C3, adaptivity gap (CONJECTURE, unchanged; a lower bound is PROVED).** *Conjecture:* the gap between adaptive and non-adaptive determining sets is bounded by a function of the conflict hypergraph's rank. *Proved in Lean (P136, P143):* an accurate adaptive `QueryTree` uses a determining protocol set, so it needs at least the minimum hitting-set number of distinct protocols; each hypothesis's trace hits all its local conflicts. The rank bound itself is not addressed.
- **C4, compositional frames (PARTLY PROVED; Lean, P134).** For a product of frames, indistinguishability and determinacy decompose componentwise, and a protocol decisive for a component query is decisive for the product query. This is one inclusion of the conjectured union characterization. The converse inclusion for "separable" queries is not proved. `profile_factor_compile` (P141) is the one-line decode identity behind the Ur-Compiler's factoring, not a proof of C4.
- **C6, reach vs choice (withdrawn in its strong form, Spike 10c F3).** The conjecture was that any two rules that fit a task choose the same completions. Hand-written error-driven rules do (Spike 10b), but meta-learned rules with terms acting directly on the weights fit equally well and choose a cheapest completion far less often (72–84% against 96%). Revised form: the completion distribution is fixed by the architecture and initialization only for rules whose first-layer update is driven by the error alone.
- **C7, minimal observational power for learning.** For each element of the atlas there is a least observational power (and symmetry group) whose dictionary contains a rule that learns it. Power A is excluded by Theorem 12. Spike 10c: a broadcast error with permutation symmetry suffices for all 222 four-input elements (order 2, 7 terms). Whether the orthogonal or signed-permutation dictionaries suffice is open; search found 41 and 24 elements, which are lower bounds.
- **C8, Curie principle for learning.** For any architecture and training rule that are equivariant under a task's symmetry group G, the mass that training assigns to an orbit O of minimal mechanisms decreases with |O|. Equivalently, it increases with the size of the subgroup of G that fixes the mechanism. Open: (a) a mechanism (candidate: symmetric configurations are attracting under the averaged dynamics, cf. arXiv:2309.16932); (b) whether β is universal or depends on architecture; (c) transfer to non-Boolean domains, such as group-operation tasks, where G is large and known. **Update (Spike 26):** (c) is supported on one non-Boolean domain. When trained nets complete partial operation tables on a 3-element carrier, β = −1.85 [−2.72, −1.08], and the completions are associative 9.6× as often as chance.
- **C9, tilted-volume law (temperature form REFUTED by Spike 20).** λ does not depend on optimizer, weight decay or horizon. It does depend on the activation: ReLU gives no tilt.
- **C10, origin of the tilt (REFUTED by Spike 22).** The conjecture was that the tilt arises because gradient *moves* units, which ReLU's dead side prevents, so leaky slopes would restore it. Leaky ReLU does not restore it (λ falls from 1.2 to 0.3 as the slope grows to 0.3, against 11.5 for tanh), and nearly every unit changes function under every activation (≥ 97.8%). Spike 21 also rules out the output-weight credit ratchet: removing the w₂ factor from the gradient leaves λ unchanged. What Spike 21 does establish: at initialization the unit distribution is exactly the volume measure (γ = 1.00, λ = 0.0), and the tilt forms within ~100 steps.
- **C11, oddness or saturation (REFUTED by Spike 24).** Sigmoid and clipped ReLU have the tilt without being odd. Arcsinh has it without saturating.
- **C12, positive homogeneity (REFUTED by Spike 27).** Homogeneous activations do lack the tilt. But softplus, which is not homogeneous, lacks it too (λ = 2.0). Removing ReLU's rescaling symmetry does not restore it (λ = 1.2).
- **C13, indicator alignment (SUPPORTED, prospectively, by Spike 28).** The information tilt λ is strong when a unit's output mostly records *which side* of its hyperplane an input lies on. The measure is R² = corr(φ(x), 1[x > 0])², with x ~ N(0, 4). The rule was found after the fact on 15 activations. It was then tested on 9 new ones with predictions fixed in advance, and all three hypotheses held:
  - R² ≥ 0.77 gave λ 9.5–11.6;
  - R² ≤ 0.50 gave λ 2.0–2.1;
  - Spearman ρ was 0.83;
  - clipping ReLU at c = 1, 2, 4 gave λ = 10.5, 6.7, 2.0.

  Proposed mechanism: an indicator-like unit hands the readout its threshold function t, so the loss gradient that moves the unit depends on t's information about the target. A graded unit hands over distance, so what is selected is the usefulness of a ramp. Open: the middle zone (R² ≈ 0.6) is not decided by this R², which uses a fixed pre-activation scale rather than the trained one. Spike 23 shows the tilt acting at the level of single steps: of the available neighbouring cones, units step into the more informative one (μ = 3.9) and, separately, the more symmetric one (β = 0.26), beyond distance.
- **C14, interpretability–generalization trade-off (REFUTED as a mechanism by Spike 30).** Spike 29's anti-correlation between tilt and held-out accuracy is inherited from the activations' initial kernels (ρ(λ, kernel accuracy) = −0.73). With the kernel controlled for, the tilt is unrelated to held-out accuracy (ρ = −0.03).
- **C15′, why these nets generalize: kernel prior plus a positive feature-learning update (SUPPORTED by Spike 30).** The activation's initial NTK fixes the generalization prior. It ranks held-out accuracy across 24 activations at ρ = 0.81–0.92, and nets agree with it on 76% of unseen inputs. Feature learning departs from the kernel, more so in tilted activations (ρ = −0.61), and where it does it is right 55% of the time (+2.4 points, in 23 of 24 activations). Open: why graded activations have better kernels on this atlas (candidate: smoother decay with Hamming distance).
- **C16, degree-1 spectral bias (REFUTED by Spike 31).** The targets' Walsh energy is mostly at degree 2 (0.44), and activations with more degree-1 weight have worse priors (ρ = −0.46). What holds instead is known theory: a kernel whose degree spectrum matches the targets' beats every activation kernel (spectral bias / task–model alignment; Bordelon, Canatar & Pehlevan). Degree spectra explain the activation ranking only weakly (ρ ≈ 0.3). Next candidate: the constant mode μ₀ (pull toward the seen majority). Caveat for all generalization claims here: targets are 39.6% ones, so balanced accuracy must be reported; on it, nets are at 0.52–0.56.
- **C17, training as the init-prior Bayes posterior (PARTLY SUPPORTED, Spike 32).** The exact weight-space-volume posterior predicts trained nets' held-out outputs better than the NTK (agreement 0.800 vs 0.763, in all 24 activations). But the nets generalize better than this posterior in 24 of 24 activations, and their improvement over the kernel is not in it. So generalization here = init prior (most of *what* is predicted) + a positive effect of the training dynamics that is not Bayesian under the init prior.
- **C18, the tilt carries the gain beyond the init prior (NOT SUPPORTED, Spike 33; not refuted).** Feature learning is necessary: frozen-feature nets fall *below* the init-prior posterior (−0.010), and trained-feature nets beat it in 18 of 18 cells (+0.025). Across cells, gain tracks both λ (ρ = 0.67) and feature movement (ρ = 0.59), which are confounded (ρ = 0.77). Within an activation (post hoc), gain tracks movement (0.58) more than λ (0.27), and the negative-tilt |x| gains most under plain GD. Leading reading: feature *movement* improves on the init prior, and the tilt is a by-product in saturating activations. Separating test: Spike 34 dose–response.
- **C19, Occam (minimum circuit cost) as the missing prior (NOT SUPPORTED at n = 4, Spike 34).** The compiler's cheapest completion reaches 0.552 balanced, beating 15 of 24 activations' nets without training. But where training departs from Bayes-under-init it does not move toward Occam (45.2%), and volume tie-breaking hurts. Cause: at n = 4 about 10 of 16 completions tie at the minimum cost, so the prior is too coarse. Untested at n ≥ 5, where it predicts sharper separation.
- **C19′, feature learning as approximate minimum-circuit search (PARTLY SUPPORTED: holds and replicates on clean targets, fails on real data in Spike 45; Spike 36: departures from the kernel go toward Occam in 73–81% of cases in all 4 fresh cells; partly causal: widening toward the lazy regime raises kernel agreement +0.048, lowers Occam agreement −0.038 and lowers held-out accuracy −0.033).** At n = 6 the init NTK generalizes at 0.79 balanced, trained nets at 0.886–0.894, and the compiler's certified Occam completion at 0.902. Nets agree with Occam on 91% of held-out inputs, against 81–83% with their own NTK. Where nets depart from the NTK, Occam sides with them 80% of the time. Training starts from the kernel prior and moves toward the minimal circuit. This revises C19's n = 4 negative (Spike 34), which was a coarseness artifact. It is consistent with Spike 9 (training picks table-cheapest functions in 88–95% of underspecified runs). *Timing (Spike 43, pre-registered, H-J two-phase core held):* the first ~10 steps change the function along the kernel-smoothed target K f\* (agreement 0.77–0.81). On held-out inputs where K f\* and the Occam completion disagree, the early change sides with K f\* (S = 0.39–0.40 through step 10). S then turns toward Occam from step 30, passes 0.5 by step 100 and ends at 0.72. Plain GD shows the same two phases. This matches Nichani et al.'s first-step feature K f\*. *Depth (Spike 44, pre-registered, H-K REFUTED at this scale):* at matched parameters, three-layer nets agree with Occam slightly less (−0.003, −0.007) and stay closer to their own kernel. The Occam pull is a first-layer feature-learning effect, not a depth effect, for targets that two layers represent exactly. *Scope (Spike 45, pre-registered):* the pull generalizes to other clean target classes (H45.1 held: cost-4 targets 0.72, symmetric functions 0.90, DNF 0.67), weakens with label noise (0.58 with 5 of 48 labels flipped), and **fails on real data** (H45.2 REFUTED: Breast Cancer 0.29, Diabetes 0.45, Digits 0.56; only Wine 0.74). On real tasks the kernel predicts the net better than Occam in 3 of 4 datasets (H45.3 refuted), and the kernel generalizes better than the trained net in 3 of 4 (H45.4 refuted). C19′ is therefore a statement about clean, structured targets. *Scale (Spike 48, pre-registered):* at 8 labelled inputs per dimension the pull is 0.72 at n = 8 and 0.65 at n = 10 (0.80 at n = 6), so it persists and shrinks (H48.1 neither); with 75% of inputs seen at n = 8 it is 0.94. Nets beat their kernel at both sizes (H48.3 held). The pull appears to track how well the seen data determine the minimum circuit. The boundary is label noise (Spike 46, H46.1 held: the pull is 0.83 with no flipped labels, 0.66 with 2 of 48, 0.57 with 5 or 8).
- **C20′, under label noise nets follow a simpler circuit plus memorized exceptions (NOT SUPPORTED, Spike 46; not refuted).** With the exact cost–error frontier computed by the compiler, the frontier point one cost level below the exact fit predicts noisy-label nets no better than the exact-fit circuit (differences −0.004 and +0.006, bars ∓0.02), and beats the kernel on only 1 of 3 real datasets. Noise makes the net less like any circuit: its best circuit agreement falls from 0.89 to 0.75. Exploratory: a two-part-code (MDL) circuit generalizes better than the trained net under noise (0.77 vs 0.70 at 8 flips), so the compiler denoises better than training does here.
- **C21, constrained collapse (REFUTED by Spike 47).** The conjecture was that a hidden layer, unable to collapse to the class for a non-threshold target, collapses onto the cells of a minimum circuit. At 4 inputs over all 128 cost-3 function classes, a width-8 layer is a function of a minimum circuit's cell in 0.08% of nets; the best minimum circuit explains 56% of the representation's variance and the best of all 441,330 two-hyperplane partitions 73%. Minimum circuits are over-represented (the top partition is one in 5.9% of nets, 700 times chance) but not what the layer settles on. So C19′'s function-level agreement does not come from the representation becoming the minimum circuit.
- **C22, consensus law (PARTLY SUPPORTED, Spike 49).** Call a held-out input forced if every minimum circuit consistent with the seen labels gives it the same value. Trained nets output the forced value on 97.9–99.1% of forced inputs, the same at n = 8 and 10 and from 48 to 144 seen inputs (H49.1, H49.2 held), and where they leave their kernel on a forced input they go to the forced value 82–95% of the time (H49.3 held). The decline of the Occam pull with n (Spike 48) is a decline in the fraction of forced inputs (17–81%), not in adherence. Caveat (H49.4 neither): forced inputs are mostly easy ones, where the kernel is also right 87–97% of the time; the net's edge is +2 to +12 points and clears the pre-registered +5 only with more data.
- **C23, graded consensus (PARTLY SUPPORTED, Spike 50).** The share of minimum circuits outputting 1 at a held-out input tracks the share of independently trained nets that do (Spearman 0.76–0.79 at n = 8 and 10; H50.3 held), and inputs on which circuits split evenly are the ones on which seeds split (15–18% vs 1.4–1.9%; H50.4 held). As a predictor of a single net it reaches 0.91–0.93, short of the pre-registered 0.93 in two of three cells (H50.1, H50.2 neither). The majority of minimum circuits generalizes better than one trained net (0.89–0.95 vs 0.88–0.92 balanced accuracy). **On real data (Spike 101, P225):** with 20 samples the circuit majority predicts trained nets better than the kernel on 4 of 6 real datasets (not Breast Cancer or Diabetes), and seeds split where circuits split (ρ 0.62–0.85); Spike 45's real-data failure was partly a predictor artefact. **Scaled (Spike 179, P311):** at n = 8 it holds at width 32 and on cost-4 (three-unit) targets, with ρ 0.73–0.78 and a margin over the kernel of +0.04 to +0.08. **Quantitative (Spike 194, P321):** the circuit share predicts the seed share within MAE 0.06–0.10 at n = 8 and 10, beating calibrated kernels in every cell.
- **C24, trained nets reason like a rational nonmonotonic logic (NEITHER, Spike 51).** At n = 4 over 384 tasks, nets' confident conclusions violate Cautious Monotony in 4.3% of instances (H51.1 held), Cut in 5.9% and Rational Monotony in 15.0% (neither). Under counter-evidence they retract 35% of conclusions, in the logic's direction (96% of their retractions are also the minimal-model relation's) but only 48% of what the logic retracts: they are stubborn. The kernel is as cumulative and more rationally monotone, so rationality does not distinguish nets from kernels.
- **C29, symmetry determines concept geometry (PARTLY SUPPORTED; tensor row REFUTED for lexical composition; Spike 53).** In the static embedding weights of 14 open models (24 matrices, rows read directly from the safetensors files), weekday and month vectors form circles: cyclic R² is significant in 85% of cases and the lowest Fourier mode dominates in all of them (H53.1 and H53.2 held). The category block structure appears in all 24 matrices and in THINGS-fMRI object cortex of all 3 subjects (H53.4 and H53.5 held), and brain and model concept geometries correlate in all 63 pairs (median ρ 0.12, H53.6a held).
  - **Refuted:** the prediction that product concepts compose as a tensor product. For month × form and weekday × form, the cycle sits in the additive part (89% of cases), and the interaction carries it in only 13% (H53.3 broken). Composition here is a direct sum, with a weak tensor residue (51% at p < 0.05).
  - **Also broken:** the strong reading that the shared grain is the group skeleton. After removing the 17-category block structure, brain–model agreement remains in 81% of pairs (H53.6b broken), so the shared structure is finer than the labelled taxonomy.
  - **Spike 54 (activations, Neuronpedia sparse codes of 4 models).** Semantic products ("Monday morning", "early January", "last Friday") at their last token are again mainly sums: the last word carries 76–93% of the variance, the other factor enters additively, and the interaction is small (relative interaction 0.05; H54.3 broken; H54.1 and H54.2 neither). The interaction still carries the cycle in 71% of cases at p < 0.05. Where the weekday is not the represented token, it is carried as much by conjunction as additively. The product row stays refuted as a description of composition; a weak structured tensor residue is real.
- **C30, justice as invariance under permuting persons (SUPPORTED, approximately; Spike 56).** Spike 55 could not read a verdict from public sparse codes. Spike 56 used the models' own verdicts (log P("unfair") − log P("fair")) from six small instruct models on CPU, over 12 acts × 30 ordered name pairs. In the three models that judge the cases correctly at ≥ 0.80:
  - names account for 3–5% of the verdict's variance, against 33–40% of the internal state's (H56.2 and H56.3 held);
  - no name moves a verdict by more than 0.21 act-SD (H56.4 held).
  The invariance is approximate: name effects are small but statistically real (permutation p ≤ 0.0002), and they measure residual bias. Weaker models are both less accurate and more name-driven (TinyLlama: 44% name share).

- **C31, economy law for concept geometry (PARTLY SUPPORTED; Spike 57).** Trained recurrent nets on automata built from known Krohn–Rhodes parts represent:
  - a reset as a near-regular simplex (H57.3 held);
  - S₃ mostly in its 2-dimensional standard representation (H57.4 held);
  - cyclic groups as 2-dimensional circles in group order with the lowest Fourier mode, but unevenly spaced (H57.2 broken on spacing).
  A direct product is a near-pure sum (interaction 0.03). A cascade carries 4.3 times more interaction than the matching product in every run, yet far less than a linear (fibred) representation needs (0.14 vs ≥ 0.60; H57.5 neither). The product half of the law holds; the cascade half holds in direction, not magnitude.
- **C32, closure law (registered test BROKEN; exploratory analysis SUPPORTS it; Spike 57).** Nets trained only on outputs do not form tight clusters at the minimal automaton's states (k-means ARI ≥ 0.95 in 21% of runs; H57.1 broken). But a linear probe recovers the minimal state with 100% accuracy in all 29 fitted nets, and the probe-state macro-dynamics are 100% deterministic, i.e. exactly lumpable. The minimal automaton (the Platonic form) is present as an exact closed coarse-graining of a richer microstate that keeps 20–27% within-state variance (Aristotle's macrostate). A confirmatory test must register the probe version.

- **C32 confirmed with causal power (HELD; Spike 58).** In all 31 fitted recurrent nets on seven automata (reset, ℤ/5, S₃, A₄, A₅, product, cascade):
  - the minimal automaton is an exactly lumpable linear coarse-graining (H58.1);
  - overwriting the macrostate makes the future follow the automaton from the new macrostate in 100% of trials (H58.2);
  - swapping micro-detail within a macrostate changes nothing (H58.3).

  The Plato–Aristotle synthesis (§9.1) holds as an experiment: abstractions are macrostates, and closed macrostates are causes. Learning cost follows the periodic table exactly (aperiodic < cyclic < solvable < non-solvable A₅; cascade > product; H58.6 held).
- **C31 revised to C31′ (minimal-faithful clause REFUTED where it is distinguishable; Spike 58, exploratory).** The learned Gram is the predicted minimal faithful character for ℤ/5, S₃ and A₄. For A₅ it is χ₄ in 5/5 runs, not the 3-dimensional icosahedral representation. All 15 non-abelian runs fit the permutation representation on the points the output reports. C31′: the geometry is the group's permutation representation on the cosets the readout distinguishes. To be tested prospectively (A₅ on 6 points predicts χ₅).

- **C31′ tested prospectively; refined to C31″ (Spike 60).**
  - **Held:** A₅ read out through 6 points gives χ₅, the readout's representation, in 3/3 fitted GRUs; the minimal faithful 3-dimensional characters are anti-correlated (H60.2 held).
  - **Broken:** S₄ read out through 6 points uses the standard representation alone, not the readout's standard ⊕ χ₂ (H60.1 broken).
  - **C31″ (post hoc, fits 18/18 fitted runs):** a trained recurrent net represents a group concept by the *faithful constituents of the group's permutation representation on what its readout distinguishes*.
  - **Transformers:** 2 layers fitted neither S₄ nor A₅ (H60.5 broken, both fail), so the substrate comparison and the Barrington grading remain untested.

- **The predictive-state law (SUPPORTED; C31‴ REFUTED; Spike 62).** Compression to the smallest faithful, readout-sufficient set (C31‴) is refuted on five new readouts (H62.1–H62.3 broken): networks keep unfaithful constituents (χ₂, sign) as their dominant geometry. The exact predictive-state kernel, the Gram matrix of expected future outputs computed from the automaton alone (FOUNDATIONS §11.4), predicts the observed best character in every fitted case of Spikes 60 and 62 except one (S₄ via 6 points in Spike 60). Three of its predictions (S4_12b, A5_10, A5_15) were made before those runs finished, though not formally registered. **Learned geometry = predictive-state geometry** is the current law, to be confirmed by a formally pre-registered test.

- **The predictive-state law refuted as universal (Spike 66; H66.1–H66.2 broken).** For identity-only readouts the predictive kernel is diagonal (equidistant states), but networks build compact structured geometry. Its successes are confined to coset readouts of moderate size. The S₄ 6-point anomaly replicated (standard, 3/3). **Closure discards the unobservable p-part** (ℤ/6 read mod 3: c mod 2 undecodable, probe 0.54; H66.3 held). Post-hoc synthesis C37: predictive structure decides the geometry when it is low-rank and structured; architectural bias (compact, low-frequency, faithful) decides it when the predictive state is degenerate.

- **C34, invariance of shared meaning (SUPPORTED; Spikes 64, 68).** Static lexicons of 14 models are rotated copies of a common frame in their leading dimensions (no gluing obstruction; P195). For concepts in context in 5 small models, unrelated models share shape (CKA 0.84) and a common frame up to rotation (Procrustes R² 0.46), but not raw coordinates (axis excess ≤ 0.20). A model and its own fine-tune share coordinates (0.97). What independent learners share is the concept's invariant shape and a frame defined up to one rotation each, never their coordinates.

- **C36, linearising cover (SUPPORTED; Spike 70, pre-registered; H70.1, H70.2, H70.4 held, H70.3 neither).** With a guard the networks pass (R² ≥ 0.99), GRUs trained to output only the axis uuᵀ represent the signed direction: the double cover S² → RP², not the minimal quotient. Their degree-1 geometry matches sign-trained networks, the sign is perfectly decodable, and antipodes stay apart (P203). Continuous closure keeps a bit the readout cannot see when dropping it would break the linearity of the dynamics. The candidate reconciliation with discrete closure (the coarsest quotient on which the dynamics act linearly at small dimension) is untested. **Spike 72:** the cover persists when rotations are input in the degree-2 representation, so C38 (input encoding decides the cover) is **refuted** (P206). Candidate C40 (untested): when letters are near-identity, a smoothness pull selects the lowest-frequency faithful representation. **Spike 73:** C38 refuted on the discrete side too (A₅ fed χ₃ letters still builds χ₅, P207). **C41, gated smoothness (post hoc):** the leader is the smoothest constituent (along the letters) among those with predictive share ≥ θ; it fits 46/48 cyclic runs over Spikes 69–73 and must be tested prospectively. **Spike 74:** C41 (gated smoothness) **refuted** as a deterministic law prospectively (68%; P208): when several constituents carry predictive energy, the leader is a seed lottery. The robust shape law: geometry lies in the readout's energetic constituents, and a clearly dominant multiplicity-weighted one leads.

- **Substrate independence (SUPPORTED; Spike 75, pre-registered, H75.1–H75.4 held).** Closure (discarding the unobservable part) and the predictive-energy shape law hold alike for a gradient-trained GRU, an exact Hankel-SVD spectral learner (no neurons, no gradients) and an evolution-strategies GRU (no gradients); a fixed random reservoir shows neither and its geometry ignores the readout (P209, P210). The laws describe a target — the top of the Hankel (Ho–Kalman) realisation — reached by adaptive predictive learners, not a property of one architecture or learning rule (`charter/FOUNDATIONS.md` §14).

- **Energy as variational principle (REFUTED; Spike 76, H76.1–H76.4 broken).** Width limits, state noise and training time do not act on learned constituents as the truncated-realisation / information-bottleneck picture predicts; under pressure cyclic learners pick the smoothest letter action (P211). Post-hoc C42: value (predictive energy) minus implementation cost (distance of letter actions from identity).

- **C43, selection with one exchange rate (SUPPORTED prospectively; Spike 77, H77.1–H77.3 held).** P(ρ) ∝ e_ρ^α·exp(−λ c_ρ): predictive value (energy share) traded against dynamical cost (distance of input actions from identity) at one exchange rate λ/α predicts the leading representation of 11 new automata in 98% of runs, in both directions; resource pressure raises the rate like a temperature (P212). Interpretation and relation to FEP, enaction and relativity in `charter/FOUNDATIONS.md` §16. **Spike 78 (loopholes):** holds on unselected automata (93.5%), for LSTM, tanh RNN and SGD-trained GRU with the parameters frozen, on whitened geometry, and against a richer model; exchange rates are learner-specific (1.9–3.3); the cost depends on the repertoire of actions, not on their usage frequencies (H78.4 neither) (P213). **Spike 79:** generalises to unselected non-abelian automata (29/30) and to transformers (H79.3 held); the cost index is the mean minimum kinetic cost of input actions, but its exact form (chord vs geodesic) is not resolved by the data (P214). **Spike 81: bounded.** The generalisation to automata without symmetry fails (22–39%; P216): the rule is a law of symmetric systems. **Spike 82:** in pretrained LMs the number geometry leads with the predicted counting circle (non-discriminating), with parity a strong secondary mode (P215). **Spike 80:** holds for a converged gradient-free learner (7/9) and in non-abelian groups where cost and energy disagree (78%); the kinetic (minimum-dissipation) cost form is preferred (P217). **Spike 85:** the frozen rule predicts the *whole* number spectrum of three pretrained LMs (ρ 0.47–0.70; H85.1–H85.2 held), but nearly all of it is the value term; with a transition-derived repertoire the cost adds ≤ 0.015 (P219). **Spike 86 (mechanism):** the value term acts through early growth rates (energy raises the linear growth of a block, robust to block dimension), but the cost term does not act on early growth and the race winner leads only 58% of the time; weight decay does not raise the exchange rate. The rule is not a pure growth-rate race; cost acts after the linear phase (P221).

- **C44, closure all the way down (HELD for groups; PARTIAL for monoids; Spike 83).** The dominant learned geometry of a group concept is an invariant subspace of the input actions; for irreversible (merge/reset) concepts it is only approximately invariant, and less so than predictive-kernel eigenvectors (P218). The principle connecting symmetric and irreversible concepts remains open (`charter/FOUNDATIONS.md` §17).
- **C45, the head of the observable module (MIXED; Spike 84).** On irreversible automata the top learned direction lies in the (π-orthogonal) head rather than the radical layer (27/37, H84.2 held), but head concentration misses its bar (78%, H84.1 neither); H84.3 was vacuous. Exploratory: in every automaton the dominant learned direction is the output vector itself (median squared alignment 0.96); the head is a quotient O/rad·O whose canonical lift is the generator o, not the π-complement. **C45′ (candidate, untested):** a learner leads with the generator of its observable module; for groups o splits over complemented isotypic blocks and value against cost chooses among them, for monoids no complement exists and the generator is the only canonical piece (P220). **Spike 87: C45′ refuted as substrate-general.** On fresh automata the output vector dominates a linearly read-out GRU (85%) and beats every structural rival, but with a trained nonlinear readout the alignment falls to 0.61 (27% pass): the generator lead is a readout effect (P223). The irreversible-case principle remains open; the Harder–Narasimhan ordering is the next candidate.

- **C37, two regimes (STRUCTURED HALF SUPPORTED as a leading-component law; DEGENERATE HALF REFUTED; Spike 69, pre-registered with predictions).**
  - *Spike 71 (pre-registered head-to-head):* the leading constituent follows **multiplicity-weighted** predictive energy (share ∝ m²C). It beats the dimension-discounted AGF utility (Kunin et al. 2025, extrapolated) and the minimum-orbit predictor (Wu et al. 2025) in 8/8 runs where they disagree (P204), and it is robust to reparametrisation.
  - *Refuted:* low-dimension tie-breaking and persistence of the first-emerging geometry, since learning passes through stages (P205).
  - *Open:* ties and cyclic counters depend on the letters, with a pull toward the smooth k = ±1 circle.
  - *Supported:* where the predictive kernel has a unique top isotypic component, GRUs build it as the leading constituent in 29/34 runs, including unfaithful ones (P201).
  - *Refuted:* the full Gram is not the kernel (H69.1–H69.2 broken).
  - *Refuted:* with identity readouts, networks do not build the minimal faithful representation (H69.4 broken). In Q₈, A₄ and S₃, abelian letter counts lead.
  - *Ties:* in permutation readouts, multiplicity-1 constituents carry equal predictive energy (lemma, FOUNDATIONS §11.4), and ties are broken by the generating set. The S₄ pair "anomaly" is dynamical and does not generalise: A₄ on pairs follows the kernel to its unfaithful constituent (P202).

- **Semantic primes as the lexicon's elements (REFUTED in model lexicons; Spike 59).** In 24 embedding matrices of 14 open models, Wierzbicka's 67 single-word prime exponents reconstruct concrete nouns *worse* than frequency-matched real words in every matrix (H59.1 broken; median z −3.8), and abstract words no better (H59.2 broken). Prime decompositions agree across models beyond chance (H59.3 held), but an exploratory control shows random frequency-matched dictionaries agree as much or more (concrete 2.07–2.18 vs primes 1.84 shared atoms; abstract 2.95–3.15 vs 2.93): the agreement is shared model geometry, not a property of the primes. The lexical periodic table is not made of these words in these spaces; its elements must be found from data.

- **Data-driven lexical elements (NONE FOUND at the word-embedding level; Spike 61).** Sparse dictionaries (256 atoms, 5 per word) learned independently in 14 models' input embeddings over 6,163 shared words do not match across models better than principal directions (median matched correlation 0.148 vs 0.146; H61.1 neither), and no atom is universal (0/256; H61.2 broken). Rotation-invariant geometry is strongly shared (linear CKA median 0.59; exploratory). So lexicons share a shape without a basis. The table's elements, if any, are operations on representations (as with automata), not a set of word-level directions.

- **C5, trust-indexed escalation (PROVED in an assumed linear-gain model; Lean, P139).** Given per-claim cost and impact, the threshold policy `0 < impact − ratio·cost` maximizes total net benefit over all escalation policies on any finite claim list and is unique on non-tie claims (`threshold_escalation_optimal`). The proof is pointwise maximization summed. The open part is whether escalation gains are additive across claims that share dependencies (the ledger's `affected_by` sets overlap).

- **Refuted (2026-12-04), two joint bets with Synesism.** *Canonicity = invariance* (B1) and *the shared structure carries exactly what relations fix* (B2) both failed, as pre-registered and replicated in two independent runs (Spikes 120–121, P242–P243).
  - Across independently trained nets, the part of the hidden code that separates task-indistinguishable inputs is as shared as the task-symmetric part.
  - Plato's-Key transfer carries answers whether or not the task's symmetry fixes them.
  - So what learners share is not limited to the task's Ω-profile. It includes structure that comes from the shared inputs and the architecture.

## 6. What this does *not* claim, and what is already known

A literature review (`charter/LITERATURE_REVIEW.md`, 2026-11-11) found prior work for most of the core. **The theory is a synthesis of known results in one machine-checked framework, not new mathematics.**

| Part | Already known as |
|---|---|
| Thm 1–2 (Galois connection) | Formal Concept Analysis (Wille; Ganter & Wille) |
| Thm 3 (duality) | Rough-set discernibility for features; separating systems for experiments (Hyttinen et al. 2013; Shanmugam et al. 2015); teaching sets for examples |
| Thm 4 | Core and unique reduct in rough sets |
| Thm 6–7 | Version spaces; causal identifiability |
| Thm 8 | Assumption-based truth maintenance tracks the premises; the ordered warrant and its optimality were not found |
| Thm 12 | Necessity of a backward channel (Baldi & Sadowski, as cited by Perin et al.) |
| Atlas method | Minimal threshold networks by integer programming, including partially specified functions (Cameron 1964; Hopcroft & Mattson 1965) |
| Spike 10b volume and grokking results | Volume hypothesis literature; Omnigrok |

What remains ours: the integration, the Lean development, kernel-checked certificates on running code, and exact small-scale measurements. The open hypotheses most likely to be new are H-A to H-F in the review.

Further limits:
- The frame does not capture every epistemic situation. Probabilistic protocols, costs and partial observation are only partly covered: C1 and C3 are open.
- The formalized theorems say nothing about the real world beyond their hypotheses. Whether an empirical setup is a protocol frame with exact observations is an empirical claim with its own warrant.


---

## 7. Quantitative Morphisms, Markov Contraction, Interpretant & Ville Bounds, and Verified Networks (2026-11-13, Gemini; merged with corrections)


> **Merge note.** Written by Gemini on `master`. Spike and claim numbers were renumbered at the merge (Spikes 11–16 → 37–42, P058–P078 → P131–P151). The Lean results compile with standard axioms only. Two readings were corrected: §7.3's `peirce_pragmatic_maxim` is duality (Thm 1) applied to the composed observation map, and the Peirce interpretation adds no mathematical content. The empirical items in §7.5 come from a spike that was not pre-registered, so they are exploratory.

The Lean 4 formalization (`proofs/lean/Theory.lean` §§17–19 and `proofs/lean/Cerp.lean` Part D, checked cleanly in `Lean 4.12.0` under standard axioms `{propext, Classical.choice, Quot.sound}`) and Spike 42 experiments extend Sections 2–5 in four directions while clarifying hard combinatorial and empirical barriers:

### 7.1 Indexed Protocol-Frame Morphisms & Lossy-Composition Obstruction (`Theory.lean` §17, P144)
For indexed protocol frames `(Φ₁, Φ₂)` and morphisms `FrameHom`:
- **`frameHom_indist`, `frameHom_determines_pullback`**: Exact query determinacy pulls back contravariantly along protocol-preserving morphisms.
- **`queryApprox_comp`, `frameHom_eps_determines_pullback`, `frameHom_eps_metric_pullback`**: Quantitative `ε`-determinacy (`EpsDetermines`) composes additively (`ε₁ + ε₂`) across stacked abstractions/metrics and pulls back along `FrameHom`.
- **`lossy_composition_obstruction`**: An explicit 3-point finite protocol system witnesses that exact query loss across coarse abstraction stages creates non-trivial indeterminacy that cannot be recovered locally without enriching $\Omega$ (motivating sheaf/cohomological obstruction invariants as future work).

### 7.2 Constructive Finite Markov-Kernel Data-Processing Contraction (`Theory.lean` §18, P145)
Using explicit finite rational/real discrete distributions over `Fin n`:
- **`tv_deterministic_dpi`**: Deterministic pushforward maps never increase total-variation distance.
- **`markov_kernel_dpi`, `markov_kernel_dpi_comp`**: Finite stochastic Markov kernels satisfy $D_{\mathrm{TV}}(K \mu, K \nu) \le D_{\mathrm{TV}}(\mu, \nu)$ and compose inductively across multi-step transitions (this *motivates*, but does not ground, the Ur-Compiler's `stochastic_lts` horizon bound: that bound is a union bound `T·(1 − max p)` and does not use these theorems; audit item 4, 2026-12-04).

### 7.3 Peircean Triadic Semiosis & Anytime-Valid Ville/Optional Stopping (`Theory.lean` §19, P146)
- **`indist_implies_pragEquiv`, `peirce_pragmatic_maxim`**: With signs `rep : P → H → S` and an interpretant `interp : P → S → Act`, objects indistinguishable by their signs are indistinguishable in practical consequence, and a query determined through the interpretant is determined by the signs. Only this direction is proved: the converse needs `interp` to be injective on the relevant signs. Both facts follow from Theorem 3 and congruence; the Peircean reading is an interpretation, not extra mathematics (corrected by the 2026-11-17 audit).
- **`applyStop_preserves_supermartingale`, `optional_stopping_supermartingale`, `ville_anytime_valid_bound`**: Over finite horizons `T`, any adapted causal stopping policy preserves the discrete nonnegative supermartingale property and obeys Ville's anytime-valid inequality ($\mathbb{P}(\max_{t \le T} M_t \ge \alpha) \le \mathbb{E}[M_0]/\alpha$). Connecting concrete `cerp/epistemics.py` empirical tests directly to instances of `ville_anytime_valid_bound` remains an open bridge.

### 7.4 Verified Integer-Weight `ThresholdNet` Emission (`Cerp.lean` Part D, P147–P148)
- `Cerp.lean` Part D defines executable integer-weight linear-threshold DAGs (`TNode`, `evalTNet`, `tnetScoped`) and verifies compiler outputs against canonical `Expr` specs via both exhaustive kernel checking (`decideTNetEquivExpr_correct`) and linear-time LRAT hint-indexed Tseitin miters (`tseitinTNetMiter_lrat_unsat_implies_equiv`, Python bridge `prove_tnet_equivalence_lrat` + `verify_threshold_net_equiv`).
- **Measured scaling bottleneck:** `pbToExpr` expands a fan-in-`d` threshold neuron using an exponential $O(2^d)$ Shannon `ite` tree. Consequently, pure-kernel `by decide` passes `xor3` (4 `TNode`s, 173 clauses, 8 LRAT steps) in `219.37s` but times out (`>900s`) on `xor4` (5 `TNode`s, 431 clauses, 16 LRAT steps), where `native_decide` succeeds in `14.78s`. A linear $O(d \cdot w)$ binary-adder pseudo-Boolean encoding in `Cerp.lean` is required before kernel LRAT net verification scales to high-fan-in multi-layer networks.

### 7.5 Spike 42 Empirical Corrections & Negative Results (P149–P151)
- **Local rule variance (`test_localrules.py`):** The `0.875 < 0.9` score (deterministic for a given platform and seed, not intermittent) on `rng(1)` gen 3 reflects Monte-Carlo initialization variance of pure backprop (`mean=0.9521`, `min=0.875` over 20 seeds), not CEM dropping backprop (`a[bp]=1.0`).
- **Width coarsening (`H-A` vs `H-D`, $n=8$):** Single-unit alignment fades with width (`0.3713` at $W=8 \to 0.3062$ at $W=32$) while linear subspace $R^2$ climbs to `0.9850` (`SPIKE_42_REPORT.md` §2).
- **`XOR6` (`H-C`) & `parity5` (`H-E`):** `32/64` fails to grok (`0/9` seeds up to 3,000 steps); at `48/64`, unregularized Adam reaches `0.9375` while `wd=0.01` exhibits anti-parity collapse (`0.2292`). Bounded-weight CP-SAT (`|w| <= 4`) verifies `chain(5,3)` (`3` neurons, `sat` `0.596s`) vs depth-2 `[3,1]` (`4` neurons, `unsat` `17.539s`), and `[3,1]` `unsat` for `parity4` (`13.985s`), leaving unbounded $\mathbb{R}^4$ Lean mechanization of `parity4 >= 5` open past the $\binom{1882}{3}$ enumeration barrier.

- **Refuted, Spike 102 (P226): the Occam pull as symmetry entropy of noise.** Following Portilheiro et al. (arXiv:2611.27889), positive-temperature Langevin training should favour inactive units and so the minimum circuit. In the training regime it does the opposite: noise turns units on (median 6 → 7) and lowers agreement with the minimum circuit (0.890 → 0.866). The pull arises at zero temperature.

- **2026-12-03, five tests from the literature (Spikes 103–107).**
  - The first hidden layer is *partially canonical* for the minimum circuit (P227): units move toward the circuit's hyperplanes beyond rotation. This is the first positive answer on what the layer represents (A9).
  - Epiplexity rises with minimum circuit cost across the 4-input atlas (P228), giving the atlas an information coordinate.
  - The Occam pull is **not** set by the initial kernel (P230, refuted). With P226 (not noise), its mechanism must lie in the label-driven dynamics after the kernel phase.
  - GRU codes for automata are rotation-free (P229).
  - The Fisher razor is not the counting rule in its defined form (P231).

- **Plato's Key on the atlas (Spike 108, P232).** Trained nets share their hidden code up to one rotation and scale, across seeds, activations and widths: a rotated donor key writes the donor's held-out answer into a recipient, and rotations compose. The shared content leans toward the minimum circuit: circuit answers transfer more easily. This joins the universality line (C29, A11) to the Occam pull.

- **The belief state is a gauge-invariant object (Spike 109, P233).** Across GRU seeds and readouts, the hidden state after a prefix is the same object up to one rotation: rotated into another GRU, it makes that GRU continue exactly from the donor's automaton state (99.3–99.9%). This is the first substrate-level invariant for the irreversible case, where static Gram geometry could not discriminate (P224, P229). Transformers approach it as they learn (exploratory).

- **Spikes 110–112 on the shared state.**
  - Its *identity* is invariant across learners (P233), while its *metric* follows the current output, not future distinguishability (P234).
  - A belief-state objective moves transformers toward it without raising their accuracy (P236). How close a transformer's state is to it tracks how well it learned (ρ 0.88).
  - The circuit bias of the shared geometry on the atlas survives control for margin (P235).

- **Spikes 113–115.**
  - The shared state is a *common refinement* of the minimal automaton, indexed by recent history and identical across learners up to rotation (P237).
  - Transformers reach it under a belief-state objective, more so at depth 4 (transfer 0.92), without becoming more accurate (P239).
  - Plato's Key and its circuit bias hold at n = 8. On real data the bias is half as large (P238).

- **Spikes 116–117.**
  - The shared refinement of the minimal automaton is stable under longer training and weight decay, and stays learner-invariant (P240). The minimal automaton is a coarse-graining of what networks learn, not its endpoint.
  - Transformers that fail an automaton lose the state as the sequence lengthens; they do not misread it (P241). Attention reaches the shared state but does not maintain it.

- **Spikes 118–119.**
  - The refinement is a decaying trace of the last few letters in every recurrent learner. Gated learners (GRU, LSTM) carry the *same* trace up to rotation; the ungated tanh-RNN does not (P244).
  - Transformer failure is a composition-depth limit: error saturates near 10% after about 25 letters, whatever the training length or NextLat (P245).
  - One GRU layer on top of the depth-4 transformer removes the limit: the hybrid fits all 16 automata with zero late-position error, and its state transfers into a separately trained GRU at 0.998 (Spike 128, P260). The failure is architectural; gated recurrence is what maintains the shared state.
  - An ungated tanh-RNN layer does nearly the same (Spike 141, P266): 14 of 16 automata fit, late error 0.004, transfer into a GRU 0.96. The depth limit is about having no recurrent state, not about gating; gating sharpens agreement with the shared state (0.998).

- **The Occam pull is function-first (Spike 122, P246).** Outputs move toward the circuit majority during the exit from the kernel phase (steps 30–100), before hidden units align with the circuit's hyperplanes. Unit discovery is staged, one hyperplane at a time, but comes after. A derivation of the pull must work at the level of the function update, not unit discovery.

- **Mechanism located: early kernel adaptation (Spike 123, P247).** Within the first 100 steps the first layer reshapes the network's tangent kernel. Kernel regression with the adapted kernel completes the minimum circuit (0.81 vs 0.67 at initialisation). Freezing the first layer after step 100 keeps 71% of the pull. The Occam pull is the kernel the first layer learns at the exit from the lazy phase. The open question is why that update favours small circuits.

- **Mechanism of the Occam pull, as of Spikes 123–125 (P247–P249).**
  - In the first ~100 steps, each hidden unit is repeatedly tilted toward the label–input correlation inside its own sensitive slab: the local Chow vector, sign(W2_j) Σ (y − ½) σ′(w_j·x + b_j)[x; 1].
  - Iterating this flow, with no residual feedback needed, yields a kernel whose regression completes the minimum circuit.
  - It is optimiser-independent and first-layer driven. A single giant step is not enough.
  - The analytic task left: show that the fixed points of the iterated local-Chow flow are the minimum circuit's hyperplanes for threshold-circuit targets.

- **Spikes 126–127.**
  - The GRU history refinement is derived by the GRU's own linearised update (R² 0.91; P250).
  - The mechanism of the Occam pull is the *residual-driven* local-Chow flow (P251):
    - the local label correlation starts each unit toward the circuit;
    - residual feedback spreads the units over the circuit's different hyperplanes, one at a time (staged, P246).

    Without residual feedback the flow collapses and cannot fit.

- **A mechanistic predictor (Spike 130, P252).** Greedy residual boosting over threshold units, with no circuit search and no training, predicts trained nets with agreement 0.86 against the circuit majority's 0.90 and the kernel's 0.80. That is 60% of the kernel-to-circuit gap. The residual-driven mechanism generates most of the Occam pull. Joint refinement is the candidate for the remainder.

- **A reduced mechanism reproduces the nets (Spike 132, P255).** Units moving only by their local correlation with the label residual, with an exact readout, predict trained nets at 0.943. That is better than the minimum-circuit majority (0.903). The Occam pull is a consequence of this local residual-correlation dynamic. Ceiling and ablations: Spike 133.

- **THE MECHANISM OF THE OCCAM PULL (Spikes 122–133, P246–P256).**
  - For two-layer nets on Boolean tasks, the pull is produced by a **local, residual-driven correlation flow of the first-layer units**: each unit moves along sign(a_j) Σ (y − p) σ′(w_j·x + b_j)[x; 1].
  - A reduced model with only this flow and an exact readout predicts a trained net as well as other trained nets do (0.943, ratio 1.000). The minimum-circuit majority (0.903) approximates what this dynamic computes.
  - Locality (σ′) is necessary; residual feedback spreads units over different hyperplanes.
  - Excluded along the way: noise, the initial kernel, the Fisher razor, unit-first discovery, a single giant step, fixed-weight flow, and global greedy selection.
  - Open: a theorem on the flow's fixed points for threshold-circuit targets, and prospective tests at n = 8, width 32, and depth.

- **The mechanism on real data (Spike 135, P258).** On six real datasets the reduced mechanism predicts trained nets at the seed ceiling (5 of 6). It explains Breast Cancer and Diabetes, where the circuit majority had lost to the kernel. The circuit majority is an approximation; the local residual-correlation flow is the account.
- **The mechanism tracks the activation (Spike 136, P259).** With ReLU's hard window σ′ the reduced flow predicts ReLU nets at their seed ceiling, and with tanh's σ′ it predicts tanh nets at theirs. The matched model beats the mismatched one by 2–3 points, and on cells where the two activations' nets disagree, each model sides with its own activation (59% vs 5%). The locality window σ′ is where the activation's inductive bias enters.
- **The mechanism holds for wide nets (Spike 137, P261).** Unchanged except for width, the flow predicts width-32 and width-128 nets at 99.7% and 99.5% of the seed ceiling. Wider nets agree with each other more (ceiling 0.942 → 0.967), and the model rises with them; the kernel barely moves. The account is not tied to near-minimal width.
- **The mechanism on raw real-valued inputs (Spike 154, P279).** On 8×8 handwritten digits (64 standardised pixels, 40 training images, width 32), the unchanged flow predicts trained nets' outputs on unseen images at 98.6% of the seed ceiling. On this nearly linearly separable data the kernel is almost as good, so feature learning barely changes the answer.
- **The mechanism selects minimum-cost completions (Spike 139, P262).** Exhaustively at n = 4, with exact circuit costs, the flow's completions are minimum-cost in 87% of runs, matching trained nets (88%) against chance (54%). The selected completion is a near-fixed point of the flow (97% unchanged after a tenfold longer run). This is the mechanism-to-law link, verified exhaustively but not yet proved. The 13% misses are structured (Spike 143, P267). They occur five times as often where the initial kernel favours a non-minimal completion, yet almost never at the kernel's own completion. Every miss is one cost level above the minimum, about one bit away, and nets make the same miss. An unconditional 'stable completions are minimum-cost' theorem is false at n = 4; the kernel biases the endpoint.
- **Not a kernel fixed point (Spike 144, P268).** The completion equals what ridge regression with its own final tangent kernel predicts in only 70% of runs (25% for the initial kernel). A derivation has to work with the features and the logistic readout, not with a linearised kernel.
- **Not cost descent (Spike 148, P272).** The misses are not local minima of circuit cost; four in five sit one bit from a cheaper completion. The flow's selection correlates with minimum cost but is not a descent on it. Three theorem forms are now refuted at n = 4 (unconditional minimum, kernel fixed point, local descent). Exploratory: the misses contradict their seen neighbours, i.e. they look like over-linear extrapolations. Where the seen cells' linear trend contradicts every minimum-cost completion, the flow misses 87% of the time, against 8.5% elsewhere (Spike 151, P273). It does not then take the linear answer: it resolves the conflict in a third way. The flow is more linear than the minimum circuit overall, consistent with starting from the Chow direction.
- **Weight norm, not speed (Spike 152, P280).** Scoring all 16 completions at n = 4: the completion a width-8 net fits with the smallest weight norm is the nets' choice two times in three. Circuit cost, crediting ties, manages one in six, and the NTK norm about one in four. A speed prior (what is learned fastest from the run's own start) gets 38%. Circuit cost picks the right class of completions; weight norm picks the member.
- **The objective is close to the ℓ₁ path norm (Spike 155, P282).** The flow normalises each unit's step separately, so it is steepest descent in a block-ℓ∞ geometry. For logistic loss, such descent tends toward maximum margin in the dual norm, the ℓ₁ path norm Σⱼ|aⱼ|‖wⱼ‖. A linear program computing the minimum-path-norm completion, with no training at all, predicts the nets' choice on 76.5% of n = 4 tasks and their held-out bits at 0.870 (the flow itself 0.889). It also has minimum circuit cost 89% of the time. The theory now has three levels:
  - a mechanism: the local residual-correlation flow;
  - an approximate objective: minimum ℓ₁ path norm;
  - a coarse correlate: minimum circuit cost.
- **Tracking failure too (Spike 156, P283).** On sparse XOR hidden in noise, nets with 60 samples fail to learn and disagree with each other. The flow still reproduces them at 99% of the ceiling.
- **No depth advantage at n = 5 (Spike 157, P284).** For every symmetric function at n = 5, depth 3 does not lower threshold-circuit cost (|w| ≤ 4).
- **The path norm's ceiling (Spike 159, P286).** Neither a 4× finer LP nor 4× wider nets move agreement past 76%. The ℓ₁ path norm is the dominant bias, not the whole objective: about a quarter of the nets' choices need another term (finite-time logistic dynamics, tanh saturation or Adam geometry are the candidates).
- **Where the flow weakens (Spike 158, P285).** On sparse XOR with partial feature learning and heavy seed disagreement, the flow falls to 94.5% of the ceiling. This is the first clear drop while features are being learned. It still matches the nets' generalisation gain exactly, so it learns what they learn but not which points each gets wrong.
- **The flow repaired (Spike 161, P288).** The drop on sparse XOR was the reduced flow's simplification. With Adam's per-coordinate scaling, or with a co-trained readout, on the same local residual-correlation direction, the flow is back at the seed ceiling (1.006 and 0.995).
- **No static objective for the last quarter (Spike 160, P287).** Removing saturation (ReLU), changing optimiser geometry, or changing the margin does not improve on the path norm's 76%. The rest is decided by the finite-time dynamics on partial data. The path norm is the best *static* description; the flow is the complete one. Derivation sketch: `research/FLOW_PATH_NORM_DERIVATION.md`.
- **When the last quarter is decided (Spike 164, P290).** On the tasks the path norm misses, the flow's agreement with the nets jumps from 0.19 to 0.49 between steps 30 and 100, the early feature-learning window, and not at initialisation. The reduced flow carries about half of this path-dependent information.
- **Step 1 of the derivation is proved (P291, Lean).** The flow's per-unit-normalised update exactly minimises the linearised loss over the block ball ‖Δⱼ‖ ≤ rⱼ. Its minimum is −Σⱼ rⱼ‖gⱼ‖, the ℓ₁-over-units dual norm. Steps 2–3 (the max-margin transfer) remain open.
- **One simulator for all regimes (Spike 165, P292).** The Adam-scaled flow is at the seed ceiling on the Boolean settings (1.002, 0.997) and on noisy sparse XOR (1.006). Uniform statement: each hidden unit follows the σ′-weighted correlation of its input with the label residual, scaled as the optimiser scales it.
- **Prospective test of the flow law (Spike 177, P310; P309).** Predictions of the Occam-sides fraction committed before training were within 0.002–0.055 of the outcome in four fresh cells, with a systematic over-prediction of about 0.045 in three; task by task r = 0.93. The two-phase timing of P152 did **not** replicate in these cells (refuted as a general claim): at width 16 the early change is at chance, and the Occam pull grows monotonically from the start.
- **The flow law, prospectively (Spike 185, P316; closes A3).** Scored per run as nets are, the unchanged Adam-scaled flow predicted the Occam-sides fraction in 8 never-trained cells (fresh tasks, two widths, two activations) within 0.03 in all 8 (max 0.027), with task-level r = 0.955. The Occam pull is now *derived* from a stated dynamical law and verified prospectively, which is E2's test for its mechanism gap. Spike 177's bias was itself the consensus law: a majority of flow runs is more Occam than one run.
- **…and at n = 8 (Spike 192, P324).** Unchanged, committed before training: 8/8 cells within 0.024, r = 0.92 over 800 tasks, with a small systematic over-prediction (+0.017).
- **…and at n = 10 (Spike 198, P328).** 4/4 cells within 0.028, r = 0.93. The law is now prospective from n = 5 to n = 10, with a small, consistently positive bias (larger for ReLU). **The residual (Spikes 203, 206, 207; P335–P337):** it is ReLU-specific (+0.02) and is not horizon, step size, readout, dead units, momentum or weight decay. It lies in what the deterministic flow omits, most plausibly sampling noise. **Spike 209 (P339)** excludes readout ridge too: the bias *grows* with λ (+0.021 → +0.035).
- **No kernel-first phase (Spike 190, P320).** At width 8 too, the early change is at chance and the Occam pull rises from the start; P152's two phases were particular to one cell. Timing is therefore not a separate phenomenon to explain: the flow law covers the whole trajectory.

### The unified selection law (from 2026-12-10; `research/UNIFIED_THEORY.md`)

**Conjecture.** A trained learner completes unseen inputs by sampling P(f) ∝ Σ_d exp(−β·C_L(d)) over descriptions d of f in its own dictionary. The cheap units are hyperplanes in a rich MLP, RKHS functions in a lazy one and states in a recurrent net. The kernel, the consensus law, the path-norm argmin and the fewer-meanings completion are limits or dictionary choices of this one law.

**First test (Spike 210, P340, n = 4, exact costs): supported.**
- A two-term law exp(−β·cost − κ·kernel distance) fits held-out completions best: −2.18 nats/run, against −2.40 for the argmin and −2.77 for uniform.
- The kernel term is needed even in the rich regime (+0.147).
- β does not depend on the task (2.29 vs 2.06).
- The reduced flow has the same β and κ.
- Not yet shown: that the graded β beats the argmin by the pre-registered margin (+0.069 against a bar of 0.10).

**Second test (Spike 211, P341, GRU completions): supported.**
- The same form holds with Nerode states as the cost and output frequency as the smooth term.
- β at step 300 is 1.12 (95% CI 0.32–2.36).
- The cost share rises at every checkpoint, 0.18 → 0.52 (ρ = 1.0), as predicted by β growing with training time.
- The two-term gain held out is small (+0.016 nats/decision on 30 cases).

**Geometric face (Spike 212, P342): supported.**
- Deeper Nerode distinctions are less separated relative to the mean width of their states (ρ = −0.44, 416 pairs).
- The mean-width meaning index certifies exact extraction without labels (AUC 0.96).

**Regime (Spike 214, P344): supported.** One law describes rich and lazy GD nets. As α goes 1 → 30, β falls (1.86 → 1.49) and κ rises (1.15 → 1.53), and the two-term form wins at every α.

**The energy is the path norm (Spike 217, P346): supported, decisively.**
- With the exact ℓ₁ path norm of each completion as the cost, the law fits nets at −1.12 nats/run, against −2.18 for circuit size + kernel.
- Circuit size and kernel distance add nothing once the path norm is in (both get small negative weights).
- Revised law: P(f) ∝ exp(−β·PN(f)), with β ≈ 3.4. Its cost is the one the optimisation geometry defines (P291, P296).

**Prospective at n = 6 (Spike 218, P348): supported, decisively.** With β frozen at n = 4, the path-norm law scores −0.92 nats/run on n = 6 completions, against −3.35 for the kernel law and −4.16 for uniform. The refitted β is within 2% of the frozen one.

**One constant across training methods (Spike 221, P351): supported.**
- In the rich regime, β ≈ 3.3 is shared by Adam and GD, by widths 4–64 and by tanh and ReLU, with the path norm computed in each activation's dictionary. Refitted β spans only 2.75–3.62.
- Laziness and width bring the kernel term back (gain 0.10 → 0.33) and lower β to about 2.

**The form is a description length (Spike 223, P353).** Selection is log-linear in the path norm itself (best in 14 of 16 sets), not in the margin 1/PN (which loses in all 11 rich sets). Three derivations of β ≈ 3.3 have been refuted: unit recruitment, init measure and margin noise.

**β anneals (Spike 224, P354).** β rises monotonically through training for GD and Adam (to 3.46 and 3.50 at 4,000 steps). Exploratory: it grows about 0.19 per doubling of steps, the logarithmic annealing schedule, so '3.3' may be the value at our training length rather than a constant. **Prospective test (Spike 225, P356): β saturates.** GD rises from 3.46 to 3.79 between 4k and 64k steps with shrinking gains; Adam plateaus at 3.95. So β approaches a ceiling near 4: it is neither a constant nor an unbounded log-t schedule. **β runs on the flow clock (Spike 227, P359):** halving the learning rate gives the same β at twice the steps, within 0.3%, so β = β(lr·t) is a gradient-flow quantity. A saturating fit puts β∞ near 4.7, but the asymptote is not yet pinned. **The mechanism (Spike 234, P364): β is made by the margin flow.** With squared loss, nets interpolate and stop: their completions are identical at τ = 100, 400 and 1,600, and β stays at 1.63. From the same init, logistic β rises to 3.50. The sharpening of the law happens after the data are fitted. It is the exponential-tail loss's slow directional convergence towards minimum-norm KKT points (Lyu & Li 2020), whose norm for two-layer nets is the path norm. See `research/MARGIN_FLOW_THEORY.md`. **Representation cost, measured (Spike 235, P365):** the minimum weight norm found by weight-decayed training recovers the MLP energy (ρ 0.97 with the path norm). For a layer-normed transformer, the same measurement explains nothing: layer norm makes much of its norm scale-free. The transformer half of the theory's energy claim is unconfirmed. **β is set by the reachable margin (Spike 238, P368):** label smoothing, which makes the optimal margin finite, freezes β at 1.99, 2.45 and 2.86 for ε = 0.2, 0.05 and 0.01, against 3.65 unsmoothed. Exploratory: β ≈ 1.2 + ln(margin cap). Tested prospectively (Spike 239, P369): this relation predicts logistic β from the measured margin within 3–6%, narrowly missing the 5% bar, with a systematic underprediction. **Densely calibrated (Spike 240, P370):** for GD, β = 1.15 + 1.07·ln m across seven smoothing levels, and it retrodicts unsmoothed GD within 2%. Smoothing and training time move β along one margin axis. Adam is 12–13% sharper in margin than in β, pointing to a different margin geometry.

**Mechanism reuse (Spike 243, P371).** A net pretrained on function A, then fitted to B, completes B's unseen inputs with A's labels 88% of the time (fresh nets: 51%). Redrawing only the first layer removes the effect entirely (51%). The selection law explains it: A's hidden units are already-paid-for atoms of the dictionary, so A-consistent completions are cheap. Subliminal learning (Nief et al. 2026) is this law at scale. The effect is graded (Spike 246, P375): 96% → 78% as the conflict grows from 1 to 6 seen cells. **Refuted (Spike 247, P376):** weight tying does not change transformer selection at n = 4. **Predicted from first principles (Spike 248, P377):** the energy of a completion for a pretrained net is the path norm of the correction to its existing output. With one parameter this beats the fitted reuse law.

**Limits of the margin law (Spikes 249–251).** With fixed norms and a fixed output scale, β still rises with time and falls as the scale grows (P378), so the margin is not the universal state variable. Adam follows its own law with GD's unit slope in ln(margin) and a lower intercept (P379). Transformer selection is flat over a smoothness energy, with no hidden per-task structure (P380). Directional convergence does not set β either (P381); transformer β ignores readout scale (P382); and choosing real-data pretraining donors by edit cost does not help (P383). **Transformer basis (Spikes 255–260).** The transformer energy is the known sensitivity / low-degree bias: transformers pick minimum-degree interpolators 27% of the time against 21% for MLPs (P384). Layer norm is a minor part of it (P385), per-candidate sharpness is not the energy (P386), and transformer β does not anneal (P387). Training noise acts as selection temperature (P388). See `research/TRANSFORMER_BASIS.md` and `research/CATEGORICAL_FRAMEWORK.md`. **Alignment (Spike 264, P392).** Generalisation is alignment between the learner's energy and the structure of the target. On the same tasks, transformers beat MLPs exactly where the truth is cheaper under sensitivity than under path norm (ρ 0.51), and each architecture's law predicts its per-task accuracy (ρ 0.75 and 0.89). This joins the selection law (learner side) to a model of natural data structure (data side; Brill, Rahman & Greenspan 2026). **Prospective test (Spike 265, P405):** on tasks built before training, the transformer wins where the truth is the sensitivity minimum (0.87 vs 0.70) and the MLP wins where it is the path-norm minimum (0.82 vs 0.56): interaction 0.43. **Refuted proxy (Spike 267, P406):** with families labelled by surface locality at n = 16, the prediction reversed (interaction −0.04). A 3-position threshold is cheap under both energies, and the transformer wins it. Alignment has to be stated with the learners' own energies, not with intuitive 'locality'. **Not the carrier (Spike 270, P407):** the input AGOP's concept energy neither leads the completion nor carries the alignment at n = 4. Early outputs already fix the completion (ρ 0.84–0.97 at 10% of training), and the transformer's AGOP carries no completion information. **Restored at n = 16 (Spike 268, P410):** with families defined by the computed energies (path-norm residual on total influence), alignment holds on 16-bit strings: interaction 0.25, against −0.04 for intuitive families. The MLP-aligned side is mostly parities, so the energies recover the transformer's sensitivity bias rather than assuming it.

**The energy belongs to the architecture (Spike 228, P357).** On the same n = 4 tasks, transformers complete by total variation on the cube (the number of edges a completion cuts; +0.23 nats/run over the path norm), while MLPs complete by the path norm (+1.21 over total variation). The law's form exp(−β·cost) is shared; its energy is each architecture's own dictionary: a local smoother for attention, a sparse circuit for the MLP.

**The transformer's energy, refined (Spike 230, P360).** Smoothness at distances 1–4 improves on distance 1 alone a little (+0.08 nats/run); a permutation-symmetry (set-function) cost adds nothing, despite mean pooling. All costs together leave the transformer law at 1.17 nats/run above uniform against 1.77 for the MLP. Its seeds also agree less (exploratory), so the transformer selects more flatly: a lower effective β, not only a different energy.

**Sequences (Spike 231, P361).** The law reaches free-running generation: GRUs trained on Sturmian prefixes extend them with the true, minimal-complexity continuation in 69% of runs (chance 1/256). A factor-complexity law beats uniform by 1.70 nats/decision. A penalised refit (Spike 232, P362) settles the comparison: complexity alone beats the order-3 Markov law by 0.61 nats/decision and adds 0.63 to it, at every penalty tried. In free-running generation the description-length term dominates the frequency term. **Deconfounded (Spike 233, P363):** on prefixes chosen so that the minimum-complexity and Markov-favoured continuations disagree, GRUs pick minimal complexity in 81% of runs and the Markov favourite in 2.6%. This holds even for prefixes a Markov chain generated (48% vs 6%), where frequency is the true rule. The recurrent learner samples by description length, not by the statistics of its data.

**Refuted application (Spike 229, P358).** Initialising the first layer from units of nets trained on synthetic threshold circuits does not improve real-data generalisation: pooled −0.005 (CI −0.009 to −0.001), and inherited directions do not beat norm-matched random ones. A synthetic-family dictionary prior is not the right prior for these real tasks.

**Refuted derivation step (Spike 215, P345).** β does not fall with width (1.70 → 1.84 over widths 4–64), so it is not a per-unit recruitment probability. κ rises with width (0.72 → 1.41), as kernel concentration predicts.

**Refuted application (Spike 213, P343).** A selector that picks the trained seed closest to the flow ties the standard most-central-seed selector on real data (−0.002). Consistent with the law: seeds already sample its distribution, so F2 gains must come from changing that distribution.

### Concept geometry is inherited through recall (Spikes 219–220, P349–P350)

A two-way association inherits the partner's geometry only when it is learned by recalling the partner's representation (ρ 0.90), not by labelling (ρ 0.02). This is a mechanism for the macaque colour–shape result (Loggia et al. 2026). It fits the unified law: under recall, one shared code per concept is the cheap description.

### Syntax and semantics (the unification line, from 2026-12-06)

The programme's founding position, against the Chomskyan independence thesis, is that syntax and semantics are logically connected at the core. Two first tests:
- **Boolean completion (Spike 166, P293).** The syntactic objective the nets follow (ℓ₁ path norm) is correlated with a semantic property of the completed function: its total influence, the stability of its meaning under single-input changes (ρ = 0.58 within tasks). The two are connected, but the nets choose by the syntactic face. Semantics alone predicts poorly (26%), and the combination adds nothing.
- **Learned state geometry (Spike 167, P294).** In GRUs trained on automata, the distance between hidden states follows the *semantic* distance between states (how soon a continuation separates them: a graded Myhill–Nerode metric), far more than syntactic recency (median ρ 0.81 vs 0.19, 16/16). Within one meaning the geometry is syntactic (the history trace, ρ 0.47). The learned representation is therefore hierarchical: semantics sets the metric, and syntax fills in where semantics is silent.
- **An order-free Nerode count (Spike 170, P295).** Counting the distinct residual subfunctions over all partial observations, with no input order, is the best semantic predictor of completions (32%). It is the one most tied to the path norm (ρ 0.61), but selection still follows the syntactic norm.
- **Reading.** For *representations*, semantics organises syntax (P294). For *selection among completions*, a syntactic norm is the operative variable, but it is itself semantically grounded (P293). Neither level is independent of the other. The new theorem target is the graded Myhill–Nerode embedding: why do gradient learners embed the Nerode metric?
- **Step 3 identity proved (P296, Lean).** For homogeneous units, the minimum over function-preserving rescalings of the ℓ₂ weight cost is exactly the ℓ₁ path norm. With P291 (step 1), only step 2 of the derivation, the max-margin transfer, remains open.
- **The metric is logical, not statistical (Spike 168, P297).** Learned distances follow the *shortest* continuation that separates two states (median ρ 0.77), not how often random continuations separate them (0.46; it wins in only 1/15). Learners encode the logical depth of distinguishability.
- **Universal in gated learners, carried by gating, purified by latent prediction (Spike 169, P298).** LSTMs are as semantic as GRUs (16/16). The ungated tanh-RNN is not (semantic = syntactic). A latent-prediction (JEPA-like) objective cuts the syntactic residue within meanings by 60%. Architecture (gates) and objective (latent prediction) are the two handles on where a learner sits between syntax and semantics.
- **Plato's Key without keys (Spike 171, P299; P300).** Two independently trained GRUs, run on different random inputs and compared only through their state-distance matrices, are aligned perfectly by exact Gromov–Wasserstein matching in all 16 automata. A theorem explains why this always works for minimal automata (P300, proved in Lean with no axioms): Nerode-minimality forbids any symmetry. That is exactly the identifiability condition of unpaired alignment. Learners agree on which state is which *because* they agree on meaning.
- **Meaning first (Spike 172, P301).** During training, the semantic metric forms in the first few hundred steps (ρ_sem 0.33 → 0.80 by step 300). The structure shared across learners is in place from step 100: unpaired alignment is already perfect. The syntactic residue within meanings is there from the start at a constant level, not added later.
- **A real LM in context (Spike 173, P302).** Olmicro-275M, prompted with streams from automata it never saw, codes them mainly by surface recency at every checkpoint (middle layer: 0/8 semantic). But the more semantic its geometry, the better it infers the process (ρ 0.72), and where it infers it perfectly its last layer is organised by Nerode distance (0.81 vs 0.28). Semantic geometry is the signature of having grasped the process, in trained learners and in a general LM alike.
- **Why Nerode depth: a proved bound, nearly saturated (P303, Lean; Spike 174, P304).** If letter updates expand distances by at most Λ, the readout is L-Lipschitz and outputs have margin m, two states first separable after k letters must sit at least 2m/(LΛᵏ) apart. Trained GRUs place states within about 2× of this minimum, with distance decaying 1.18 per depth step against Λ ≈ 1.20. The graded semantic geometry is the least separation the learner's own dynamics allow, set by the *shortest* separating word.
- **Understanding and semantic geometry, across scale and layers (Spike 175, P305).** For Olmicro 275M and 810M at every layer, the semantic margin tracks in-context competence (ρ 0.91). The larger model is more semantic in every automaton. Layers become Nerode-organised only where the process is inferred exactly (810M: 6 of 15 layers).
- **Selection when syntax = semantics (Spike 176, P306).** Completing a never-observed automaton state, GRUs choose the fewer-meanings (smaller-automaton) output 76% of the time rather than the truth (24%). But where this conflicts with the majority output they split evenly, so meaning-minimisation in *selection* is not yet established.
- **Extraction by meaning, not by geometry (Spike 180, P307; Spike 181, P308; application).** Because deep-Nerode pairs must sit close (P303), geometric clustering of hidden states merges them (AUC 0.78), and even with the true number of clusters it recovers 0 of 32 automata. Letting the network's *behaviour* decide (fine quantisation, then Moore minimisation) recovers 27 of 32 exactly. Stability across resolutions certifies the result without labels (24/24 stable extractions exact). Clusters of hidden states are not meanings; the Nerode quotient of behaviour is.
- **Meanings beat frequency in selection (Spike 183, P313).** Where completing an unseen state with the fewer-meanings output goes against a 60–85% majority (and against the truth), GRUs still choose fewer meanings 70% of the time. P306's open confound is resolved: when syntax and semantics coincide, *selection* is semantic too. The representation/selection asymmetry of the Boolean case is a gap between continuous norms and meaning counts, not a preference for syntax. **Timing (Spike 201, P331, exploratory):** frequency comes first (70% majority at step 30, before the learner fits), and meaning-minimisation takes over by step 100–300. This echoes the frequency-first phases of Chan et al. 2026. **Confirmed prospectively (Spike 205, P334):** 96% majority at step 10 and 72% at step 20, then 61% fewer-meanings by step 300, as the learner comes to fit.
- **But minimisation is not a repair (Spike 182, P312; refuted).** At low data, Moore-minimising a network's behaviour makes it slightly worse (−0.018). The net's learned bias toward fewer meanings is soft; forcing exact minimality discards information its continuous state carries.
- **Transformers and training (Spikes 186–187, P317, P318).** Transformers that fit an automaton at fixed length are never extracted as small machines over their states: they do not *run* the automaton as GRUs do (consistent with positional shortcuts). A soft Nerode-consistency loss beats random merging by 0.11 but loses 0.065 to plain training: what is merged matters, but a low-data net's own equivalences are not yet a good target.
- **Foresight as a tool (Spikes 196, 199; P326, P327).** Querying labels where the flow's runs disagree beats random labels at n = 6 and 8 (+0.04). It beats the standard kernel-uncertainty rule at n = 8 (+0.011, 70% of tasks), where the kernel mis-models trained nets (P321), but not at n = 6, where the two agree. The theory's practical value for training is *knowing in advance where nets are undecided*, not a new loss.
- **Rosetta units (Spike 189, P319; after Dravid et al. 2026).** Units shared across seeds carry the held-out computation (+0.05 under ablation), but in small Boolean nets they are nearly half of all units (R ∝ m^0.87), unlike the 0.5–0.7 of large models. Few features, many redundant copies.
- **Depth, again (Spike 162, P289).** XORs of two halfspaces at n = 5 are never cheaper at depth 3. Threshold circuits at n ≤ 5 show no depth advantage in neuron count in any family tested.
- **A distribution law (Spike 153, P281).** Started from a net's own initialisation, the flow predicts that net no better than any other run of the flow. The mechanism governs the distribution of feature-learning nets, not individual seeds. Lazy nets, by contrast, are individually predictable from their linearisation.
- **Both sides of the boundary (Spike 145, P269).** With plain gradient descent in the lazy limit, nets *are* their linearisation (99.7%), and the kernel beats the flow by 14 points. In the feature-learning regime the flow beats the linearisation. Spike 138's lazy-arm failure of the kernel was an Adam effect. The theory now has a regime map: kernel when lazy, local residual-correlation flow when features learn. Sweeping α under GD (Spike 149, P276), the transition is monotone and no intermediate regime is left uncovered. But the kernel takes over early: already at α = 3, with 45% of the feature movement, nets sit closer to their own linearisation. That comparison favours the kernel, which is computed per net while the flow predicts the task-level majority.
- **Depth on parity (Spike 146, P270).** On 3- to 5-bit parity, depth-2 and depth-3 nets complete held-out inputs almost identically (98%). The layer-wise flow still predicts depth-3 nets at the ceiling, but these targets show no depth effect to explain. This is no accident at small n. At n = 4 depth can never lower threshold-circuit cost (P278): every depth-3 net with at most 4 neurons computes a function of depth-2 cost ≤ 3, and the only cost-5 functions are 4-bit parity and its complement. Targets that need depth start at n = 5.
- **Isomer volume law replicated (Spike 147, P271).** Which minimum circuit a net lands on follows its weight-space volume at n = 3 (r = 0.72, p = 0.005), on five elements.
- **Subspace code replicated (Spike 150, P274).** In wide nets the code bit of a factored n = 8 task is carried by a linear subspace (R² 0.98 at width 32), never by a single unit. P150's claimed decline of single-unit alignment with width does not replicate and is dropped. With Spikes 142, 147 and 150, every Gemini result the theory uses is now replicated or dropped (D1 closed).
- **Theorem 15 for concrete AdamW is proved (P275, Lean).** For any measurable loss invariant under a signed coordinate permutation, k AdamW steps from an i.i.d. Gaussian initialisation give a parameter law invariant under that permutation. The step's measurability and equivariance are proved, not assumed. The gradient is a central difference, as in the discrete model (P160). Gap C1 is closed. It is also proved for the analytic gradient (P277). For any continuous invariant loss, AdamW driven by partial derivatives preserves the symmetry, with no differentiability assumption. A general form covers any measurable equivariant gradient.
- **The mechanism has a boundary (Spike 138, P263).** When training is made lazy (first-layer movement cut to 7%), the flow falls to 93% of the seed ceiling. So its success is evidence about feature learning. But the nets' own initial tangent kernel does not take over in the lazy arm: it predicts them worse than the flow. The lazy side of the boundary, with Adam, is not yet accounted for.
- **The mechanism is layer-wise (Spike 140, P264).** At depth 3, each hidden unit moving by its σ′-weighted correlation with the residual it receives (backpropagated for the inner layer) predicts trained nets at 99% of the ceiling. Freezing the inner layer costs 9 points.
- **Width compression replicates (Spike 142, P265).** Under pre-registration, and against a random-unit null (33%), 94% of units in width-compressed nets are minimal-determining-set units or their coarsenings. With spare width about 30% fold. What the hidden layer represents depends on width (A9).

## Minimum cost and multiplicity, December 12 (P393–P396)

All 1,536 fitted seeds agreed with the count winner, but every first shell was unanimous. Seven symmetry classes motivate a stricter test. On Pythia-14m, protecting 0 and 5 scored 43/64 against 47/64 for plain directional sensitivity and 43/64 for perturbation magnitude. Clean scored 48/64. Normalization lost both comparisons. Across 48 distinct task orbits and 1,533 fitted seeds, count predictions beat the fixed Gaussian model on 45 tasks. On 36 sign conflicts, average support was 89.39%. On 23 eligible disjoint pairs, the observed mean change was 0.45589686435584054 and the count predictor MAE minus zero-change MAE was -0.07908165907504336. The finite two-threshold dictionary assigns equal cost to every retained description. The resulting proportion is parameter free. Whether learning samples this counting measure across dictionaries is open. A general advantage of normalized margin sensitivity is refuted in the tested transfer setting. See research/INTERVENTION-1212.md.

## Activation and finite measure, 13 December

Spikes 121301 and 121302 (P397 and P398) refute a universal advantage of the box-weighted gate count within this two-arm test. A change of activation shifted relative MAE in the predicted direction on unseen pairs. The proposed predictor switch failed to clear its preregistered improvement threshold. The quantity forced by normalized additivity is cardinality of a specified realization fibre. What counts as an atom still needs an independent explanation. See [the measure study](research/MEASURE-1213.md).

## Matched activation control

Spike 121303 (P399) supports conditioning the predictor on the activation on the same four-bit tasks. Its strongest rule uses weighted gate counts on tanh and the ReLU dictionary on ReLU. Different scales and finite direction sets may contribute. There is no universal identification of gate counts with learner probabilities.

## Five-input transfer test

Spike 121304 (P400) refutes transfer of the 121303 switching advantage to this five-input finite dictionary under either optimizer. Shared W won both comparisons. The matching effect between the two LPs survived. Gate width, sampling and dimension changed together.

## Exact two-gate representation cost (P401, P402)

Keeping the left gate accessible and varying the right weight vector defines a linear observation problem. The row space of all target and operation slices is the minimal common space of right linear measurements. The finite panel in [the rank calculation](research/TENSOR-1214.md) exhibits genuine sharing. Any interpretation as the organizing principle of gradient descent remains open.

### Symmetry and transfer (P403)

A fixed group action restricts admissible gate weights to a subspace spanned by orbit indicators. Each compatible-partner row then acts through its vector of orbit counts. Once the old panel attains full column rank in these coordinates, arbitrary new targets need no new right linear measurements within this subspace. The old five-bit panel saturates this bound at dimension 19. The learner's selection of admissible weights remains open. See [proof and conditions](research/TENSOR-1214.md).

## Codimension laws for formulas and networks, 27 December (P458–P483)

The number of programs computing a task, counted with u inert (irrelevant) inputs, encodes the task's complexity as a codimension: each part of the program the task does not need is free in the inert inputs, and each part it needs is not. Details: `research/CODIMENSION_THEOREM.md`, `research/NETWORK_CODIMENSION.md`.

- **∧/∨ formulas (PROVED; P458 in Lean, P460, P461).** deg_u N_s(f) = s − 1 − L(f) for s ≥ L + 2, with an exact leading coefficient.
- **∧/⊕ formulas (PROVED on paper, Theorem 10, P482; exact on all 1,108 exhaustive cases, P478).** deg_u N_s(f) = max over k with s ≥ L_k + 2k of [k + max(0, s − L_k − 2k − 1)], i.e. s − 1 − μ(f) for large s, μ = min_k (L_k + k): relevant leaves plus negations bought with (y ⊕ ¬y) gadgets.
- **Threshold networks, finite weight grid (PROVED on paper, Theorem 6, P471).** log_{2W+1} N_u(f)/u → w − w*(f) for one-hidden-layer networks of any width w, with w*(f) the least number of non-constant neurons. For width 2: exact support bounds 2W − 1 and W − 1 (Theorem 4′, P474), and with unit weights needed neurons take *no* inert weight (Theorem 3, P467, machine-checked).
- **Threshold networks, real weights (PROVED on paper, Theorem 7, P475).** Under a uniform box prior, log P_u(f) = −w*(f)·u log u + O(u). The rate is seen numerically at u = 9…16: slope −0.94 ± 0.23 for AND (w* = 1, P481) and −2.08 ± 0.35 for XOR (w* = 2, P484).
- **C-codim-1, needed neurons absorb no inert weights at any width (REFUTED by Spike 302, P483).**
  - It held at width 2 (Theorem 3) and for all 26 three-neuron tasks at m = 3 (P468).
  - At m = 4, 160 of 39,552 three-neuron tasks (0.4%) have counts that grow with u, in two orbit classes (384 → 480 and 7,488 → 9,456 from u = 0 to 1).
  - Mechanism: two neurons can confine a third neuron's pivotal region to a lattice slice (here x₁ + x₂ = x₃ + x₄) on which its pre-activation moves in steps of 2. A unit inert weight is then absorbed. The exponential law is unaffected: the growth is polynomial, as Theorem 6 allows.
- **ReLU networks (PROVED on paper, Theorem 8, P485).** log P_u(f)/(u log u) is pinched between −κλ₁(f) and −κλ_{1/2}(f): kinked units each cost 1/u!, and the always-on linear part costs one 1/u! in total. The two values coincide for margin-robust tasks. Numerically unconfirmed (P487, P488): at u ≤ 16 the ReLU estimators' per-cell errors (about 0.7) exceed the predicted curvature (0.58 over u = 9…16).
- **Theorem 6 without probability (2026-12-27).** A deterministic, class-by-class freezing lemma (support ≥ 3^w(w·mW + 1)) replaces Littlewood–Offord. It is machine-checked in Lean from support sizes (`Freeze.freezing_from_support`).
- **Training (P473, P476, P479).** Gradient descent orders tasks by w* as counting does. It actively suppresses inert weights on the units it uses (to <1% of initialisation). It hits the minimal width in about 58% of runs without a penalty; L2 decay does not change that, and L1 output sparsity raises it to 69–76%.

## Leap tests: the class of the razor, and phase transitions, 27 December (P490–P495)

Tests of the leap conjectures in `research/LEAPS.md`:
- **The razor's class is set by the prior's support (P491, Proposition 13).** With the networks and tasks fixed, an atom at zero in the inert prior turns the factorial razor (D ≈ −w*·log u) into an exponential one (D → w*·log q). Slopes of D on ln u are −0.05 (AND) and −0.15 (XOR), against −0.94 and −2.08 under the uniform prior. A density prior pays more per irrelevant input than description length does; a prior with an atom pays the MDL price.
- **Exact grid law (P495, Theorem 12).** On a weight grid [−W, W], the XOR count is N_u = 16·S_W(u)², with S_W a slack-budget polynomial of degree W − 1. For needed units the grid razor is polynomial with degree equal to the weight budget, and its continuum limit is Theorem 7's ℓ₁-volume law. Six counts were predicted before counting and all matched.
- **Phase transition in the volume measure, not in SGD (P492, P490).** The uniform measure's share of minimal AND mechanisms rises from 0.870 to 0.999 over u = 0…6. Gradient descent's minimal-width rate stays near 60%. **Refuted: L1, "irrelevant inputs push gradient descent toward the minimal circuit".**
- **Refuted: "the inert-absorbing three-neuron tasks are exactly the slice-with-gap tasks" (P493).** Slice-with-gap is sufficient (96/96) but misses 64 absorbers. Post hoc, these are the weight-2 threshold functions that unit-weight networks emulate with three neurons; the held-out test is Spike 313.

## Leap tests, round 2: capacity and compensation, 28 December (P498–P500)

- **Gauge capacity is the degree of the count (P499, Proposition 14).** If every network for f carries at most c non-zero inert weights, then N_u(f) = Σ_{k ≤ c} C(u, k)·Δ_k. At width 3, the parity gap has capacity 1 and weight emulation capacity 2; both were predicted exactly for all 160 absorbers at u = 3.
- **The slack-budget law at three inputs (P498).** At W = 2 the counts of 2-unit networks are polynomials of degree ≤ 2(W − 1) in u, confirmed out of sample. The no-compensation product formula is exact for four of seven function classes. **Refuted as a general law:** three classes have compensation by masked flips, and in one of them (f = 25) the channel opens only at W = 3.
- **Learning (P500).** GD keeps more inert weight on absorbing tasks. This is confounded for the weight-2 class (one live unit in real-weight networks) and partly survives for the parity-gap class.
- **Lean.** The no-compensation lemma and the unit slack budget behind Theorem 12 are machine-checked (`proofs/lean/NoCompensation.lean`).
- **Atom versus density, decided (P501).** With both priors estimated on the same draws, a Laplace prior gains a constant 0.80 nats per needed unit per irrelevant input over the uniform prior: 95% of log ρ_L(0)/ρ_U(0), with no growth in u. A peaked density rescales the factorial razor; only an atom at zero changes its class (P491).

## Round 3: the slack-region theorem, 28 December (P502–P503)

- **Theorem 15 (P503).** For grid networks whose units are all needed, N_u(f) is a sum over relevant configurations of subset-sum counts of their slack regions (the threshold shifts that keep f computed). Newton positivity, degree = capacity, the box product formula (Theorem 12) and compensation (non-box points) all follow. The 2^u-independent algorithm predicted 28/28 unseen counts at W = 4 exactly.
- **A near-atom density is still factorial (P502).** Laplace β = 0.1 (density at 0 ten times the uniform's) gains a constant 1.91 / 4.26 nats per input, with no log-u growth.
- **Capacity law proved for every u (P505).** A slack-region enumeration gives exact full-support counts for all 160 absorbing width-3 tasks and 408 non-absorbing ones. Capacities are exactly 1 (parity gap), 2 (weight emulation) and 0, so their counts are polynomials of degree 1, 2 and 0 in u for all u (computer-assisted).
- **The inert spectrum predicts learning (P504).** With popcount, real-weight width and live width controlled, GD keeps about 30% more weight on irrelevant inputs for parity-gap tasks (u = 2 and 4; task-level permutation p < 0.01).

## Round 4: the classification is complete at width 3, 28 December (P506–P508)

- **Complete inert spectrum at width 3 (P508).** A computer-assisted enumeration covers all 39,552 four-input tasks needing three unit-weight neurons, valid for every u. 39,392 are exactly constant, the 96 parity-gap tasks grow linearly (384 + 96u), and the 64 weight-2 tasks grow quadratically (7,488 + 1,968u + 192·C(u, 2)).
- **Capacity is a cube dimension (Proposition 16).** It is the dimension of the largest Hilbert cube in the slack region. Weight-2 capacity 2 comes from a parallelogram whose second generator moves the two weight-emulating units in opposite directions, a two-unit gauge direction.
- **Free units (P507).** Folding thresholds into the shifts extends Theorem 15 to unbounded slack regions (the exponential regime). It predicted 9/9 unseen counts exactly.
- **Refuted: the margin mechanism (P506).** The parity-gap learning effect is not explained by units sitting in tanh's flat region: their margins are smaller and inert weight does not track margin. The effect replicates in direction (1.23).
- **The learning mechanism is cancellation (P509).** On parity-gap tasks, gradient descent keeps inert weight that is hidden from the output by cancellation across units, mostly pairs of units: cancellation index 0.62 against 0.82, task-level p = 0.0002, and runs that cancel more keep more. This is the smooth counterpart of multi-unit slack directions. The idea came from Codex's hiding-cost result (P745 in its lane), read through the Egon peer-visibility fix.
- **Theorem 6 made exact (P510).** At m = 2, W = 1 the counts are exact exponential polynomials, verified to u = 10 from fits on small u. Constants: 9^u(75,004 + 49,344u + 8,108u²). AND-type: 3^u(168u + 608) + 16u + 16. Literals: 3^u(168u + 600) + 16u + 8. XOR: 16.
- **Generality and limits of the learning mechanism (P511–P513).** The exponential-polynomial law holds for all 54 one-unit functions at m = 3 (P511). The parity-gap learning effect is general and is much stronger in ReLU networks (7.1×). Its mechanism, however, depends on the activation. **Refuted:** "cancellation is the general mechanism" (it holds in tanh, including at u = 4, but not in ReLU) and "unit-level gating explains ReLU" (no correlation). The ReLU mechanism is open.
- **Correction (P514, P517).** The ReLU "7.1× more inert weight" (P512) was an artefact of the per-unit ratio statistic: in ReLU networks parity-gap tasks keep *less* inert weight (0.63×). The tanh effect is real when measured in norms: 2.31× per task, 1.81× within live-width strata. Retention of inert weight on parity-gap tasks is a property of saturating (tanh) networks, not of networks in general.
- **The exponential-polynomial law at W = 2 (P515, P516).** The first assumed form (quadratic polynomial part) was refuted. The correct form, 5^u·(integer quadratic) + (cubic), predicted u = 9 exactly.

## Round 8: the prior's tail sets the razor, 28 December (P518–P520)

- **Novelty check.** The atom-versus-density razor is the Bayesian-sparsity phenomenon (Castillo et al. 2012, 2015) in a new setting, not a new phenomenon. The bounded-density factorial rate is an ℓ¹ small-ball volume (`charter/LITERATURE_REVIEW.md`, 2026-12-28).
- **Theorem 17 (razor-tail, paper proof for one needed unit).** Threshold units are scale invariant, so with an unbounded prior the active weights can grow and make room for the inert ones. −log P_u is:
  - u log u for bounded support;
  - (1 − 1/β)·u log u for tails exp(−|x|^β) with β > 1;
  - Θ(u) for Laplace;
  - Θ(u^β) for β < 1;
  - Θ(log u) for polynomial tails.
- **Confirmed (P518).** By exact quadrature to u = 128:
  - an untruncated Laplace prior has an exponential razor (L/u → 1.53) with no atom at zero;
  - a Cauchy prior has a logarithmic razor (+2.13 per doubling, against 3 ln 2 predicted);
  - the coefficients are ordered by tail.
- **Correction (P520).** P501/P502's "a density only rescales the factorial razor" holds only for bounded support. The atom/density dichotomy is the bounded-support slice of the tail classification.
- **Not confirmed as registered (P518, H336.1–3 BROKEN).** The light-tailed coefficients 1, 0.75, 0.5 were missed by 0.13–0.18. The registered statistic does not cancel a log u term. A post-hoc fit gave 0.997, 0.746, 0.489.
- **Confirmed out of sample (P521, Spike 338).** With c fixed at 1, ¾, ½ and 0, the forecasts of −log P_256 were within 0.04–0.29 nats; a free fit on u = 32…256 gives 0.999, 0.748, 0.494, −0.001. Every regime of Theorem 17 is confirmed for one needed unit. The multi-unit case (Conjecture 17b) is open.
- **Real data (P519).** A Cauchy-prior Bayesian perceptron keeps 5% of its weight on 300 noise features (Gauss 88%, cube 90%) and loses half as much accuracy. The Gauss/cube contrast is within noise.
- **Lean.** The box-reduction lemma (extreme subset sums are Σv⁺ and −Σv⁻) is checked in core Lean (`proofs/lean/BoxReduction.lean`).

## Round 9: the razor law, 28 December (P522–P525)

- **Theorem 18 (two-exponent razor law; `research/RAZOR_LAW.md`).** For a scale-invariant unit, the cost of u irrelevant inputs depends only on the slack exponent p (exact correctness: ℓ¹, p = 1; probable correctness: ℓ², p = 2) and the prior's tail exponent β:
  - (1/p − 1/β)·u log u for β > p;
  - Θ(u) for β = p;
  - Θ(u^{β/p}) for β < p;
  - Θ(log u) for polynomial tails.
- **MDL is the critical line β = p** of a phase diagram, not a universal law: factorial above it, stretched below it.
- **Confirmed at p = 2 (P522).** Coefficients 0.4986, 0.2488, −0.0007 against ½, ¼, 0; Laplace γ = 0.485 against ½; Cauchy 1.054 per doubling against 1.040. Probable correctness lowers every coefficient by exactly ½.
- **Depth is a tail exponent (Proposition 19; P525).** A product of L Gaussian factors has tail exp(−(L/2)|x|^{2/L}). By exact quadrature (Spike 340):
  - depth 2 lies on the MDL line at the Laplace rate;
  - depth 3 gives u^{0.691} and depth 4 gives u^{0.516}, matching the predicted single-layer priors to within 0.002 in the exponent;
  - the depth-4 ratio test was BROKEN, 1.154 against a bound of 1.15, converging slowly;
  - the prior cost of 256 irrelevant inputs falls from 780 nats (depth 1) to 106 (depth 4). On real data (P523), Bayesian perceptrons with depth-L diagonal weights keep 88%, 77% and 47% of their weight on 300 noise features (L = 1, 2, 3), with accuracy 0.896, 0.918, 0.930.
- **Independence, not tails (Propositions 20 and 21).** Rotation-invariant priors all give the Gaussian razor. A dense Gaussian layer is rotation invariant, so dense depth gives no razor change; only multiplicative structure tied to the input coordinates does.
- **Training front (P524).** Gradient descent shows the same pattern: diagonal depth lowers the noise share from 0.878 to 0.814 to 0.717, while dense depth 2 gives 0.883. This is consistent with known implicit-bias results (Gunasekar et al. 2018). Caveat: without weight decay, gradient descent keeps its initialisation outside the data span.

## Round 10: the dual-norm law, two units, and gated networks, 28 December (P526–P528)

- **Theorem 18′ (dual norm).** If the irrelevant inputs range over a symmetric convex set Y and the unit must be correct for all of them, the slack body is the polar Y°. For ℓ^q balls, p = q/(q − 1). The razor exponent is the volume mismatch 1/p − 1/β between the polar of the input set and the prior's level set. The cube case is machine-checked (`proofs/lean/DualCube.lean`).
- **Confirmed at p = 3 and 4 (P526; 8 HELD, 1 BROKEN).**
  - the smallest predicted coefficient, 1/12 at (p, β) = (3, 4), is measured as 0.082;
  - the MDL line moves to β = 4 at p = 4 (c = −0.001);
  - the Cauchy rate scales as 1/p (0.699 and 0.521 per doubling).
  - The miss: p = 4 with Laplace, where the predicted u^{1/4} cannot be resolved at u ≤ 256.
- **Theorem 22 (exact XOR factorisation, real weights).** P_net = Σ_g P(g)·Σ P_T1·P_T2. It matches a full-network Monte Carlo at u = 0–3. It proves Conjecture 17b for XOR: twice the one-unit razor. Confirmed (P528): XOR coefficients 1.9986, 1.4968, 0.9817, 0.000 against 2, 1.5, 1, 0, and every 2-input table has the one-unit coefficient.
- **Gated MLPs (P527).** One elementwise input gate before a ReLU MLP trained with weight decay cuts the weight on 300 noise features from 0.78 to 0.48 (cancer) and from 0.67 to 0.24 (digits); two gates cut it to 0.16 and 0.016. Accuracy improves in 17–18 of 18 runs. An extra dense layer does nothing, as Proposition 21 predicts.

## Round 10: references round, razor convergence, learner-side razor, grid–continuum bridge, 30 December (P529–P534)

- **References (2026-12-30 batch of 77 works; `research/references/2026-12-30/`).** Read in full: minimal-RNN Boolean logic (2611.38168), arithmetic naturalness (2612.15655), the Boolean-ring logic of processes (2612.05777), and two marginal works. Two works are partial. 56 works are routed to Synesism. Vault receipts are pending.
- **Converged (P530, Spike 346).** Both earlier misses of the razor law were finite-u effects. By exact quadrature to u = 2^20:
  - the p = 4 Laplace exponent is 0.2505 (¼ predicted);
  - depth-3 and depth-4 Gaussian products match their effective densities to leading constant (ratios 1.0004 and 1.0037, monotone).
- **Practice at scale (P531, Spike 347).** With 1000 noise features on 4 datasets, two input gates beat group lasso on every dataset (0.923 against 0.876) and tie L1-logistic (0.922). One gate equals group lasso; dense depth is inert.
- **Learner-side razor (P529, Spike 348).** Nets' completions follow threshold cost, not 𝔽₂-algebraic simplicity:
  - cost beats ANF degree and the Gröbner normal form by 0.42 nats/run;
  - the 𝔽₂ terms add 0.0195 nats/run;
  - on top of cost and kernel distance, nets pay about 3 nats per extra essential variable.
- **The learner-side razor is a rich-regime term (P532, Spike 350).** θ_nv is 2.3–2.7 at α = 1 and stable in width, and falls to 0.83 under laziness (ρ = −1). "Present in every regime" is NEITHER.
- **Refuted: the capped-loss razor (P533, Spike 349).**
  - Proposal (a) said a margin-capped loss strengthens the razor. It does not: hinge puts more weight on noise than CE, with and without weight decay.
  - The proposal ignored scale invariance; it was never a consequence of Theorem 18.
  - Weight decay is the large effect: diagonal depth 2 + CE + λ = 10⁻² gives noise share 0.13 and accuracy 0.93, against 0.82 and 0.71 without.
- **Theorem 24 (P534, exact).**
  - For all u and M: (2M+1)^u/u! ≤ #{v ∈ ℤ^u : ‖v‖₁ ≤ M} ≤ (2M+1)^u/u!·exp(u(u−1)(2u−1)/(6(2M+1)²)).
  - Proof: the count is a Meixner–Pollaczek polynomial, whose zeros lie on Re M = −½.
  - The grid counts are the continuum volumes at the half-shifted margin, and the grid and continuum razors agree iff u³ ≪ M².
  - So the polynomial-in-u grid laws (Theorems 12 and 15) and the u log u continuum razor (Theorems 7 and 17) are the two orders of one double limit.
- **Lean hygiene.** An independent kernel replay (lean4checker, --fresh) accepts all 112 modules, and its positive control is rejected. The statement audit corrected one overstatement (Theorem 12's no-compensation check covers two configurations) and recorded two integer-only instances.
- **Conjecture 24b (P535; numerical).** Box slack bodies follow the same half-shift law. The lower bound has no violation in 17,496 exact cells; the zeros lie on Re = −½ for u ≤ 16; the second moment u(u−1)(u²−u+1)/(12(2u−1)) is exact for u ≤ 12. The proof route is open.
- **Prior volume predicts trained completions (P536, Spike 352).** The plug-in prior posterior of the initialisation distribution scores −1.806 nats/run with nothing fitted. That beats every fitted simplicity law (best −2.084). But the prior's own θ_nv is 0.65, against 3.14 trained: the size of the razor is not a prior property (H352.2 BROKEN).
- **The trained law is a tempered prior times a feature-learning razor (P537, Spike 353).** One tempering exponent is not enough (H353.2–3 BROKEN). Post hoc, log P_trained ≈ 1.34·log P_prior − 0.94·C − 2.94·nv. The kernel term is in the prior; the cost and essential-variable terms are added by training.
- **At scale, weight decay plus diagonal depth 2 matches L1-logistic (P538, Spike 351).** It scores 0.921 against 0.922, with noise share 0.08. Depth 3 underfits at the same λ, so the registered depth ordering is BROKEN. A dead-zone loss weakens the razor, replicating P533.
- **Theorem 24b (P539; exact).** The symmetric box count C_{M,M}(u) = ₃F₂(−u, u+1, −M; 1, 1; 1) is a continuous Hahn polynomial with zeros on Re M = −½. So V(M+½, M+½) ≤ C_{M,M}(u) ≤ V(M+½, M+½)·exp(u(u−1)(u²−u+1)/(6(2u−1)(2M+1)²)). Asymmetric boxes remain Conjecture 24c.
- **Weight decay is not the source of the feature-learning razor (P540, Spike 356).** 80 % of it is present at wd = 0.
- **Decomposition across widths (P541, Spike 354).** It holds at widths 4–32. The kernel term lies inside the prior at every width. The feature-learning razor grows with width at fixed output scale (2.6 → 4.0).
- **The razor is a post-fit implicit bias (P543, Spike 357).** It grows with training steps (1.4 → 2.2 under Adam) and is stronger under plain GD (2.6–2.7), still rising after the nets fit.
- **Weight decay and depth (P542, Spike 355).** The optimal λ falls with depth (0.1, 0.03, 0.01), as Proposition 19 predicts. Tuned depth 3 still trails depth 2 under GD, an optimisation limit near the origin saddle.
- **Post-fit drift (P544, Spike 358).** After fitting, 47 % of nets' completions keep changing under GD. Changes that alter the number of essential variables remove one, 81:1, while threshold cost drifts slightly up. The variable razor is a post-fit implicit bias; the cost term is set at fitting.
- **Width (P545, Spike 359).** At fixed laziness the variable razor still grows with width (2.57 → 3.59); T, β and κ do not.
- **Refuted: depth-3 slowness (P546, Spike 360).** 4× longer training leaves depth 3 unchanged. It is trapped at the origin by weight decay (for L ≥ 3, decay beats the |w|^{L−1} data gradient near 0). This corrects P542's reading.
- **Weight volume, not program length (P547, Spike 361).** An exact Solomonoff-style And/Or/Not formula prior predicts trained completions worse than uniform (-3.08). The network prior beats it by 1.28 nats/run. Tempered, it carries cost-like information, but adds nothing beyond the prior × razor law.
- **The code prior's basis matters (P549, Spike 362).** Adding a threshold primitive (MAJ₃) to the formula grammar raises its fit from −3.08 to −2.17 nats/run, which closes 72 % of the gap to the network prior (−1.81). A stack language with sharing reaches −2.66. A code prior approaches the learner's prior when its primitives match the learner's units, which is the program-side twin of P526's dictionary dependence. The network prior still wins.
- **Post-fit drops are relative decay (P550, Spike 363).** When a fitted net's completion loses a variable, that input's path-norm share falls (94 % of 85 events), kept inputs hold theirs, and the loss tracks margin growth (ρ 0.56). Inert inputs decay at a similar rate without any function change. So the post-fit razor is the known max-margin implicit bias crossing a sign threshold, not a cancellation mechanism. Candidate law: unsupported share ∝ t^(−0.13).
- **Theorem 24c: asymmetric box counts (P551).** C_{p,n}(u) ≥ V(p+½, n+½) for all u, p, n, with a matching exp(K/V) upper bound. Conjecture 24c is proved. In shifted variables the count obeys a two-parameter three-term recurrence that generalises HKM's diagonal one, and on every ray its zeros lie on the imaginary axis. The half-shift law now covers every per-unit slack body of Theorem 15.
- **Corollary 24d: XOR cells (P552).** Termwise, the half-shifted continuum count is a lower bound on Spike 314's XOR counts for all W and u. The two agree when u³ ≪ W² (ratio 1.0024 at W = 64, u = 4). The grid–continuum crossover u ~ W^{2/3} therefore holds for a two-unit task too.
- **Unsupported share is a power law in time (P553, Spikes 364–365).** After fitting, the weight share of inputs a net does not use falls as t^(−γ): γ = 0.09 for GD, 0.16 for Adam, 0.28 for AdamW. *Refuted:* the prediction that Adam would be slower (from P543). Adam is faster, yet drops variables late at the same rate as GD. The strength of the post-fit razor is therefore not set by the decay rate alone, and P543's GD-over-Adam gap needs another explanation.
- **The razor's time course (P554, Spike 366).** θ_nv grows about 0.12 nats per unit log t under GD and 0.17 under AdamW, but levels off under Adam even though Adam shrinks unsupported share fastest. GD's advantage over Adam is 40 % head start, 60 % rate. Razor growth tracks share decay under GD and AdamW and decouples under Adam.
- **The law transfers to noisy labels (P555, Spike 367).** Fitted on clean tasks, the unified law predicts what nets trained on corrupted labels do on unseen inputs, with no loss against a refit. Label noise changes which completions are admissible, not what nets prefer. Its per-cell agreement is 0.83, against 0.77 for the best circuit, 0.74 for the kernel and a seed ceiling of 0.91.
- **Refuted: saturation explains Adam's weak razor (P556, Spike 368).** The influence of unused inputs on the output also falls fastest under Adam (γ_F 0.195 vs GD's 0.092). Share decay is therefore not the driver of θ_nv; P554's link held for two optimizers and fails on the third.
- **Trained nets behave like random nets conditioned on their margin (P559, Spike 371).** With no fitted constant this predicts completions at −1.21 nats per run (plain prior −1.72, seed ceiling −1.08) and implies a path-norm rate of 2.88 against the measured 3.16. It is close to, but does not beat, P346's one-constant path-norm law (−1.15).
- **Blind, over time, and at n = 6 (P561–P564, Spikes 372–374).** The frozen path-norm law predicts fresh and noisy n = 4 tasks about as well as other trained seeds; the margin prior is 0.09–0.16 nats worse there and equal at n = 6. Margin conditioning accounts for GD against Adam, but not for GD's sharpening at constant margin. H374.3 (implied β at n = 6) is refuted as registered; the cause was mostly our smoothing, and from raw counts the implied constant is within about 13% of the measured one in all these width-8 settings (post hoc).
- **What sets β is unknown (P566, P568, Spikes 376, 378).** Two laws are refuted with frozen constants: the raw margin (fails across width and optimizer) and the normalised margin (fails under label smoothing and squared loss). β runs from 1.56 to 5.15 over ten recipes that all fit. Under label noise at n = 6 it falls to about 2.2, and the law then agrees with nets no better than the plain prior (P567).
- **The margin does not fix the constant across width (P565, Spike 375).** Implied over measured β is 0.94, 1.11, 1.16 at widths 4, 16, 32, and measured β itself rises from 2.82 to 3.91. The registered tests are NEITHER because the sampler missed its gate at widths 16 and 32. P564 is therefore an approximation near width 8, not an identity.
- **Correction: the essential-variable razor is a proxy for path norm (P560).** With path norm in the law, θ_nv falls from 3.3 to 0.07 for Adam nets. The statements above that prior volume is the best predictor (P536), and the readings of θ_nv as a razor of its own (P537–P557), omitted P346 and do not stand for this recipe. Confirmed at step 25600 for GD, Adam and AdamW (P562); Adam at wd = 0 remains to be rechecked.
- **Margin-conditioned prior, first attempt empty (P558, Spike 370).** No random net in 3·10⁸ reached a trained net's normalised margin on its own task, so the zero-constant conjecture was not tested. Post hoc, conditioning at smaller margins moves the prior towards trained nets.
- **Transfer confirmed on fresh tasks (P557, Spike 369),** up to 6 of 12 labels flipped, gap ≤ 0.011 nats per run. At n = 4 this is transfer across tasks rather than robustness to noise. The law captures 76–82 % of the attainable agreement above chance.
- **Position relative to prior work (gap K1, 2026-12-30).**
  - Simplicity bias of the parameter–function map, and "trained ≈ prior" sampling, are established: Valle-Pérez et al. 2019, Mingard et al. 2021/2025, Dingle et al. 2018. Fink 2026 proves an exact 2^(−K) razor for random deep Boolean compositions.
  - Mingard et al. call the deviations from posterior sampling "2nd-order". Semplex's distinct content is a measurement of exactly those deviations on an exact atlas: T, the essential-variable razor, its post-fit origin (P537, P543–P545, P550). It also contributes the exact counting theorems for inert inputs (Theorems 7, 18, 24–24c, Corollary 24d). The zero-location steps of Theorems 24 and 24b are prior art (P548).
