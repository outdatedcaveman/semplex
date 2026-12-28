# Complexity as an exponential codimension rate in threshold networks

**Date:** 2026-12-27 · **Status:** proved on paper:
- the lower bound;
- the carrier lemma;
- **Theorem 3**: for [2,1] networks with W = 1, tasks needing two neurons admit no inert weights, so their counts are exactly independent of u.

- **Theorem 4** (any W): a non-constant task leaves at most one neuron with large inert support, which closes the single-neuron upper bound;
- **Theorem 5** (any W): the full [2, 1] law, log_{2W+1} N_u(f)/u → 2 − w*(f).

- **Theorem 6** (any width, any W): the full law log_{2W+1} N_u(f)/u → w − w*(f), via Erdős's Littlewood–Offord bound. Paper proof.
- **Theorem 4′**: the two-neuron bounds are 2W − 1 and W − 1, independent of m (Lean: edge corollaries).
- **Theorem 7** (real weights): log P_u(f) = −w*(f)·u log u + O(u), the continuous-weight law (zonotope freezing via Brunn's theorem). Paper proof.

The combinatorial cores of Theorems 3–5 are machine-checked in Lean (`proofs/lean/NetworkWalk.lean`, `proofs/lean/NetworkTheorem4.lean`). Supported exhaustively (Spikes 290 and 291; P465, P466). · **Programme:** the network analogue of `research/CODIMENSION_THEOREM.md` (P458, P461).

## Setting

- **Inputs.** m relevant inputs x ∈ {0,1}^m and u inert inputs y ∈ {0,1}^u.
- **Network.** A one-hidden-layer threshold network [w, 1]:
  - hidden neurons h_i = [a_i·x + b_i·y ≥ t_i], i = 1…w, with integer weights in [−W, W];
  - output o = [v·h ≥ t₀];
  - thresholds range over finite integer intervals large enough to realise every behaviour. Their sizes grow linearly in u, a polynomial factor only.
- **Count.** N_u(f) is the number of parameter tuples with o(x, y) = f(x) for all x, y.
- **Complexity.** w*(f) is the least number of hidden neurons that must be non-constant and relevant in a network of the model computing f: 0 for constants, 1 for single-neuron functions, and so on. This is the "min determining width" of semplex's atlas, restricted to the weight range.

## Statement

**Exponential codimension law** (stated as a conjecture; proved for one hidden layer as Theorem 6 below). For every f realisable in the model,

  **log_{2W+1} N_u(f) / u → w − w*(f)  as u → ∞.**

Each neuron the task does not need adds a factor (2W + 1) per inert input. Neurons the task needs absorb only boundedly many inert weights; for W = 1, none at all.

## What is proved

**Lower bound (proved).**
- Take a network computing f with w* relevant non-constant neurons, and set the remaining w − w* neurons to output weight 0.
- Their incoming weights, inert ones included, are then arbitrary, giving (2W + 1)^{(w − w*)(m + u)} choices times threshold choices.
- Hence N_u(f) ≥ c · (2W + 1)^{u(w − w*)}, and lim inf log_{2W+1} N_u(f)/u ≥ w − w*(f). ∎

**Carrier lemma (proved, W = 1).** If a single hidden neuron h = [a·x + b·y ≥ t] computes a non-constant f(x) for every y, then b = 0.

*Proof.*
1. With a ∈ {−1, 0, 1}^m, changing one coordinate of x changes a·x by at most 1. So a·x takes every integer value between its minimum and maximum.
2. h(·, 0) is non-constant, so both t and t − 1 are values of a·x. Pick x₁ with a·x₁ = t and x₀ with a·x₀ = t − 1.
3. If b has a positive entry, set that inert input to 1 and the others to 0: at x₀ the sum rises to ≥ t and h flips.
4. If b has a negative entry, the symmetric choice flips h at x₁.
5. Either way h depends on y, a contradiction. ∎

For general W the same argument bounds ‖b‖₁ by the margin, which is less than W. So a carrier neuron has boundedly many nonzero inert weights, contributing a polynomial factor only.

**Consequence for [2, 1] networks whose output ignores one neuron (proved).** If the output gate depends on only one hidden neuron, that neuron is a carrier (inert weights zero for W = 1) and the other is free. These networks contribute exactly (polynomial) · 3^{u}. For constant f, both neurons are free: (polynomial) · 9^{u}.

**What is not proved.** For networks whose output gate depends genuinely on both neurons, the conjecture says those neurons absorb no inert weights for W = 1.
- The boundary flips of a neuron with a nonzero inert weight would have to be masked by the other neuron everywhere. Masking that keeps the neuron relevant is not excluded by the simple argument above.
- Spike 290 finds no such network: for every task needing both neurons, the count is *exactly independent of u*. That covers m = 2, 3 and u ≤ 5, 4.


## Theorem 3 (proved): needed neurons absorb no inert weights ([2, 1], W = 1)

**Theorem.** Let f need two neurons in the model, i.e. f is neither constant nor computable by one hidden neuron with weights in {−1, 0, 1}. Then in every [2, 1] network with hidden weights in {−1, 0, 1} computing f, all inert weights are zero. Consequently N_u(f) = N₀(f) for every u.

*Proof.*

*Reduction.*
- The output [v₁h₁ + v₂h₂ ≥ t₀] is a threshold function of (h₁, h₂): a constant, a (possibly negated) projection, or an AND/OR of possibly negated inputs. XOR is not a threshold function.
- Constants and projections would make f constant or a single neuron, so the output is an AND or an OR.
- The negation of a neuron [a·z ≥ t] is the neuron [−a·z ≥ 1 − t], still with weights in {−1, 0, 1}.
- The single-neuron class is closed under complement. Complementing f in the OR case, we may therefore assume o = g₁ ∧ g₂, with g_i = [A_i(x) + b_i·y ≥ 0] and A_i(x) = a_i·x − t_i, where a_i, b_i ∈ {−1, 0, 1}.

*Relevance.*
- Let P = {x : f(x) = 1} = {A₁ ≥ 0, A₂ ≥ 0}. P is nonempty because f is not constant 0.
- f ≠ [A₂ ≥ 0], since f is not a single neuron. So some z ∉ P has A₂(z) ≥ 0, and therefore A₁(z) ≤ −1.
- Symmetrically, with the roles of the two neurons exchanged.

*Walk lemma.* Let S = {x : A₂(x) + c ≥ 0} with x, z ∈ S. Flip the coordinates where x and z differ one at a time: first those whose flip does not lower A₂, then the rest.
- A₂ first rises from A₂(x), then falls to A₂(z), so the walk stays in S.
- A₁ changes by at most 1 per flip, since a₁ ∈ {−1, 0, 1}^m. So A₁ takes every integer value between A₁(x) and A₁(z) inside S.
- *Machine-checked end to end:*
  - `theorem3_and` (both neurons relevant, every weight in {−1, 0, 1} ⇒ every inert weight is zero), via `no_neg` and `no_pos`;
  - `theorem3_or`, by complementation (dot_neg, unit_neg).
  - Gates with negated inputs are these up to negating a neuron.
- *Machine-checked* (`proofs/lean/NetworkWalk.lean`, Lean 4.12, core only, no `sorry`; axioms propext, Classical.choice, Quot.sound): `walk` (the lemma itself, for an arbitrary second weight vector a₂ and threshold), `no_skip` (the contradiction used in steps 3 and 4 below) and `attain` (a non-constant ±1 neuron attains both t and t − 1, the core of the carrier lemma). The Lean proof uses a local induction on Hamming distance in place of the two-phase order: flip one differing coordinate j, at x if that does not lower A₂ and otherwise at z, where the same flip raises A₂, because the two changes are negatives of each other.

*No negative inert weight.*
1. Suppose b₁ₖ = −1. Set y = e_k. Every x ∈ P must still give g₁ = 1, so A₁ − 1 ≥ 0, i.e. A₁ ≥ 1 on P.
2. No x has A₁(x) = 0 and A₂(x) ≥ 0: such x would lie in P with A₁ = 0.
3. The walk inside S = {A₂ ≥ 0}, from a point of P (A₁ ≥ 1) to z (A₁ ≤ −1), passes through A₁ = 0. This is a contradiction.
4. Symmetrically, b₂ has no negative entry.

*No positive inert weight.*
1. Suppose b₁ₖ = +1. Set y = e_k; then b₂ₖ ∈ {0, 1}.
2. No x has A₁(x) = −1 and A₂(x) + b₂ₖ ≥ 0: there o = 1 at y = e_k, so x ∈ P, but A₁(x) = −1 < 0.
3. In particular A₁(z) ≠ −1, so A₁(z) ≤ −2.
4. The walk inside S = {A₂ + b₂ₖ ≥ 0}, which contains P and z, goes from A₁ ≥ 0 to A₁ ≤ −2 and passes through −1. This is a contradiction.
5. Symmetrically for b₂.

*Count.*
- Both hidden neurons are non-constant, since a constant neuron would make f a single neuron, and they use no inert weights.
- Their useful thresholds lie in [min a·x + 1, max a·x], independent of u. The output layer does not depend on u.
- Hence N_u(f) = N₀(f). ∎

*Check.* Spikes 290 and 291 find N_u(f) constant in u for every such task: 2 at m = 2, 174 at m = 3 and 6,652 at m = 4.

So the exponential codimension law is now a theorem at its two ends for [2, 1] networks:
- w* = 0 or 2: rate 9 (both neurons free) and rate 1 (exactly constant) respectively;
- w* = 1: lower bound proved, rate at least 3; upper bound conjectured. **Closed by Theorem 4 below.**

## Theorem 4 (proved on paper): a non-constant task leaves at most one neuron free ([2, 1], any W)

**Theorem 4.** Let f : {0,1}^m → {0,1} be non-constant, and take any [2, 1] network with hidden weights in [−W, W] computing f for every inert input y ∈ {0,1}^u. Then:
- (a) if the output depends on one hidden neuron h_i only, ‖b_i‖₁ ≤ mW − 1 (generalised carrier lemma; for W = 1 the carrier lemma gives b_i = 0);
- (b) in every case, min(|supp b₁|, |supp b₂|) ≤ 2mW − 1.

Hence N_u(f) ≤ C(m, W) · u^{2mW+1} · (2W + 1)^u, so lim sup log_{2W+1} N_u(f)/u ≤ 1 for every non-constant f. With the lower bound, **for w*(f) = 1 the law holds exactly: log_{2W+1} N_u(f)/u → 1, at every W.** For W = 1 the [2, 1] law is therefore proved at all three levels w* = 0, 1, 2.

*Proof.* Write g_i = [a_i·x + b_i·y ≥ t_i], P = f⁻¹(1) (non-empty and proper). Let n_i be the sum of the magnitudes of the negative entries of b_i, p_i that of the positive ones, and s_i(y) = b_i·y + n_i, the weight of the entries y "satisfies" (positive entries with y_k = 1, negative ones with y_k = 0). So 0 ≤ s_i(y) ≤ ‖b_i‖₁, and every satisfied coordinate contributes at least 1.

(a) If o = g_i or ¬g_i, then g_i(x, y) = f(x) or ¬f(x) for all y; say f. For x ∈ P and every y, a_i·x − n_i ≥ t_i; for x ∉ P and every y, a_i·x + p_i < t_i. So ‖b_i‖₁ = p_i + n_i < min_P a_i·x − max_{P^c} a_i·x ≤ ‖a_i‖₁ ≤ mW.

(b) If the output depends on both neurons, it is a threshold function of (h₁, h₂) other than XOR/XNOR, i.e. an AND or OR of literals. Negating a neuron ([−a·x − b·y ≥ 1 − t]) keeps its supports, and o = g₁ ∨ g₂ = f iff ¬g₁ ∧ ¬g₂ = ¬f. So assume o = g₁ ∧ g₂.
- Both g_i ≥ f, so a_i·x − n_i ≥ t_i on P.
- Fix x₀ ∉ P and put e_i = t_i − a_i·x₀ + n_i. Then g_i(x₀, y) = [s_i(y) ≥ e_i], and e_i ≤ min_P a_i·x − a_i·x₀ ≤ mW. Since f(x₀) = 0, no y has s₁(y) ≥ e₁ and s₂(y) ≥ e₂.
- *Case e₁ ≤ 0.* Then s₂(y) < e₂ for all y, so |supp b₂| ≤ ‖b₂‖₁ ≤ e₂ − 1 ≤ mW − 1. Symmetrically if e₂ ≤ 0.
- *Case e₁, e₂ ≥ 1.* Split supp b₁ ∪ supp b₂ into U₁ (only b₁ non-zero), U₂ (only b₂), S (both, same sign) and O (both, opposite signs). Choose y to satisfy b₁ on U₁, b₂ on U₂, both on S, b₁ on k coordinates of O and b₂ on the other |O| − k. Then s₁ ≥ |U₁| + |S| + k and s₂ ≥ |U₂| + |S| + |O| − k. A suitable k ∈ [0, |O|] exists as soon as |supp b₁| ≥ e₁, |supp b₂| ≥ e₂ and |supp b₁ ∪ supp b₂| ≥ e₁ + e₂. So one of these fails: some |supp b_i| ≤ mW − 1, or |supp b₁ ∪ supp b₂| ≤ 2mW − 1.
- In all cases min(|supp b₁|, |supp b₂|) ≤ 2mW − 1.

*Machine-checked* (`proofs/lean/NetworkTheorem4.lean`, Lean 4.12, core only, no `sorry`): `carrier_general` is (a); `greedy` is the choice of y; `theorem4b` is (b) for an AND of two neurons with any x₁ ∈ P and x₀ ∉ P; `theorem4b_W` is the bound min ≤ 2mW − 1 for weights in [−W, W]. The reduction of OR and negated gates to AND, and the final count, remain on paper.

*Count.* The output gates and thresholds give a factor polynomial in u. One neuron is arbitrary, giving (2W + 1)^{m+u} weight choices. The other has inert support at most 2mW − 1, giving at most Σ_{j<2mW} C(u, j)(2W)^j = O(u^{2mW−1}) choices. ∎

*What it leaves.* For w* = 2 and W ≥ 2 it gives rate ≤ 1. Theorem 5 closes this. General width is settled by Theorem 6. **Spike 294 (P472):** no violation of (a) or (b) over ≈3.9·10¹⁰ table pairs. Both constants are attained at m = 1 (W = 1 and 2), but at W = 1, m = 2 the worst minimum support is 1, not 3, so a sharper unit-weight bound is likely.

## Theorem 4′ (proved on paper): the bound does not depend on the number of inputs

**Theorem 4′.** In the setting of Theorem 4, for every m:
- (a′) a neuron the output reads alone has ‖b‖₁ ≤ W − 1, so b = 0 at W = 1 (the carrier lemma, without the walk);
- (b′) min(|supp b₁|, |supp b₂|) ≤ 2W − 1.

*Proof.* f is non-constant, so some edge of the cube {0,1}^m joins a point x₁ ∈ P to a point x₀ ∉ P; say they differ in coordinate j. Theorem 4's proof works for any x₁ ∈ P and x₀ ∉ P, with D_i = a_i·x₁ − a_i·x₀ in place of mW. For an edge, D_i = ±a_ij ≤ W. Then (a) gives ‖b‖₁ < W. In (b), the three cases give |supp b_i| ≤ W − 1 for some i, or |supp b₁ ∪ supp b₂| ≤ 2W − 1. ∎

*Tightness.* Spike 294 attains both bounds at m = 1 (M = 1 at W = 1; M = 3 and ‖b‖₁ = 1 at W = 2). Its broken H294.3 (M = 1, not 3, at W = 1, m = 2) is exactly what Theorem 4′ predicts. Spike 295 tests the m-independence at m = 3 (W = 1) and m = 2 (W = 2).

*Lean.* `theorem4b_edge` and `carrier_edge` in `proofs/lean/NetworkTheorem4.lean` instantiate the machine-checked `theorem4b` and `carrier_general` at an edge.

## Theorem 5 (proved on paper): the [2, 1] law holds at every weight range

**Theorem 5.** For [2, 1] threshold networks with hidden weights in [−W, W], every realisable f satisfies

  **log_{2W+1} N_u(f) / u → 2 − w*(f).**

For w*(f) = 2, both neurons' inert supports are at most 3mW − 2, so N_u(f) is polynomial in u.

*Proof.*
- **w* = 0.** The lower bound, and N_u ≤ poly(u)·(2W + 1)^{2(m+u)}.
- **w* = 1.** Theorem 4 and the lower bound.
- **w* = 2.**
  - The output depends on both neurons, since otherwise f is a single neuron. Reduce to o = g₁ ∧ g₂ as in Theorem 4; w*(¬f) = w*(f) by negation closure.
  - By Theorem 4(b), say |supp b₂| ≤ 2mW − 1; let Q = supp b₂.
  - Suppose b₁ has at least mW non-zero entries outside Q. Fix x₀ ∉ P and any y_Q. Choosing y outside Q to satisfy b₁ there gives s₁(y) ≥ mW ≥ e₁(x₀). So g₁(x₀, y) = 1, hence g₂(x₀, y) = 0. Since g₂ reads only y_Q, g₂(x₀, ·) ≡ 0.
  - On P, g₂ ≡ 1. So g₂(·, 0) computes f, and w*(f) ≤ 1, a contradiction.
  - Hence |supp b₁| ≤ (2mW − 1) + (mW − 1) = 3mW − 2. Both neurons have bounded inert support, and N_u(f) = O(u^{6mW}). ∎

*Machine-checked core* (`proofs/lean/NetworkTheorem4.lean`, `theorem5_core`; axioms propext and Quot.sound): if ‖a₁‖₁ ≤ |supp b₁ \ supp b₂|, then g₂ alone computes f.

*Reading.* At width 2 the exponential codimension law is now a theorem for every weight range: each neuron the task does not need contributes a factor 2W + 1 per inert input, and each needed neuron contributes a polynomial factor at most. For W = 1, Theorem 3 sharpens the w* = 2 case to exact constancy. The polynomial growth at W ≥ 2 is real: Spike 291 measured (20 + 8u)² for XOR. General width is settled by Theorem 6 below.

## Theorem 6 (proved on paper): the law at every width and weight range

**Theorem 6.** For [w, 1] threshold networks with hidden weights in [−W, W], every realisable f satisfies

  **log_{2W+1} N_u(f) / u → w − w*(f).**

More precisely, put B* = (wmW)². In every network computing f, at least w*(f) hidden neurons have inert support at most B*. Hence N_u(f) ≤ poly_{m,W,w}(u) · (2W + 1)^{(w − w*(f))u}.

*Anti-concentration lemma (Erdős's Littlewood–Offord bound, integer 0/1 form).* Let c₁…c_s be non-zero integers and y uniform on {0,1}^s. Then, for every integer z, P(c·y = z) ≤ C(s, ⌊s/2⌋)/2^s ≤ 1/√s.

*Proof.*
- Replacing y_k by 1 − y_k wherever c_k < 0 is a bijection of {0,1}^s that shifts c·y by a constant, so assume every c_k ≥ 1.
- Then y < y′ coordinatewise implies c·y < c·y′. So {y : c·y = z} is an antichain, and Sperner's theorem bounds its size by C(s, ⌊s/2⌋).
- The bound C(s, ⌊s/2⌋)/2^s ≤ 1/√s holds for every s ≥ 1: C(2n, n)/4ⁿ ≤ 1/√(πn), and the odd case reduces to the even one. ∎

*Freezing lemma.* A hidden neuron g = [a·x + b·y ≥ t] is constant in x at a given y unless b·y lies in the window [t − max_x a·x, t − min_x a·x − 1]. The window contains at most ‖a‖₁ ≤ mW integers.

*Deterministic freezing lemma (2026-12-27, elementary; replaces Littlewood–Offord).* Let b₁, …, b_L ∈ ([−W, W] ∩ ℤ)^u and let I₁, …, I_L be sets of at most ℓ consecutive integers. If |supp b_i| ≥ 3^L·(Lℓ + 1) for every i, then some y ∈ {0,1}^u has b_i·y ∉ I_i for all i.

*Proof.*
- Give each inert coordinate k its sign pattern σ_k = (sgn b_ik)_{i ≤ L} ∈ {−1, 0, 1}^L. Coordinates with the same pattern form a *class*.
- For each i, the coordinates of supp b_i fall into at most 3^L classes, so some class C_i with σ_i ≠ 0 has |C_i| ≥ Lℓ + 1. Call it i's *designated* class.
- Start from y = 0 and process the distinct designated classes one at a time. For a class C = {k₁, …, k_N}, consider y^{(c)} = (current y with y_{k₁} = … = y_{k_c} = 1 and the rest of C equal to 0), for c = 0…N.
- Every neuron j whose pattern on C is non-zero has b_j·y^{(c)} strictly monotone in c with integer steps of size ≥ 1, so it lies in I_j for at most ℓ values of c. Neurons with pattern 0 on C do not move.
- The bad values of c number at most Lℓ < N + 1. Choose a good c: after this step every neuron moved by C lies outside its set, and every other neuron is unchanged.
- Invariant: every neuron moved so far is outside its set. Each neuron is moved by its own designated class, and classes are disjoint, so at the end every b_i·y ∉ I_i. ∎

*Machine-checked* (`proofs/lean/Freezing.lean`, core Lean, no `sorry`; axioms propext and Quot.sound, plus Classical.choice for `designated` and `freezing_from_support`):
- `freezing`: given pairwise disjoint, sign-consistent classes of size > L·ℓ, with every large neuron moved by some class, one assignment y puts every neuron's b_j·y outside its window;
- the parts it is built from: `window_count`/`window_count_dec` (monotone integer steps meet a window of ℓ integers at most ℓ times), `fill_step_pos`/`fill_step_neg` (prefix fills along a class move b·y by ≥ 1 per coordinate, through real dot products), `class_step` and the class-by-class induction `freeze_all`.

The classes are machine-checked too. `split` refines the coordinates by each neuron's sign (≤ 3^L disjoint, sign-consistent classes), and `pigeon`/`designated` give each neuron a class it moves carrying a 3^{−L} share of its support. So **`freezing_from_support` is the whole lemma in Lean**: support ≥ 3^L(Lℓ + 1) for each of L neurons ⇒ one y with every b_j·y outside its window. What remains on paper in Theorem 6 is the reduction from networks to this lemma (a frozen neuron at y* makes the network at y* one with fewer non-constant neurons) and the final count.

With this lemma, Theorem 6 holds with B* = 3^w·(w·mW + 1) and no probability at all. The windows have at most mW integers (freezing lemma below). A neuron with inert support > B* is "large"; one y freezes all large neurons; the rest of the proof is unchanged. The Littlewood–Offord route below remains valid and gives the smaller constant (wmW)².

*Proof of Theorem 6.* (Simplified 2026-12-27, third push: the gap step of the first version was unnecessary, and the constant improves from (w + 1)^w((wmW)² + 1) to (wmW)².)
- **Large neurons.** Call a hidden neuron *large* if its inert support exceeds (wmW)².
- **Freeze.** Draw y uniformly from {0,1}^u.
  - By the two lemmas, each large neuron's b_i·y lands in its window with probability ≤ mW/√|supp b_i| < 1/w.
  - There are at most w large neurons, so by the union bound some y* puts every one of them outside its window, i.e. makes each constant in x.
- **Contradiction.** At y*:
  - every hidden neuron is a neuron in x with a shifted threshold [a_i·x ≥ t_i − b_i·y*], valid in the model because thresholds realise every behaviour;
  - the large ones are constants.
  - The network still computes f, because it does so for every y. So w*(f) ≤ w − #large.
- (The first version also set the small neurons' inputs to 0. That is not needed: whatever y* is, a small neuron at y* is a valid neuron in x.)
- **Count.** At least w*(f) neurons are not large, so their support is ≤ B*.
  - Choosing which neurons are small: 2^w.
  - Each small neuron's inert weights: Σ_{j≤B*} C(u, j)(2W)^j = O(u^{B*}).
  - Each other neuron: (2W + 1)^{m+u}.
  - Thresholds and the output layer: polynomial in u.
  - So N_u(f) ≤ poly(u)·(2W + 1)^{(w − w*)u}. With the lower bound, the limit is w − w*(f). ∎

*Remarks.*
- The constants are far from sharp: Theorem 3 gives support 0 at W = 1 for w = 2, and Theorem 4 gives 2mW − 1. The proof gives the rate, not the polynomial factor.
- *Deeper networks.* Inert inputs enter only the first layer, so the same freezing argument applies to any feed-forward threshold architecture: the rate is w₁ − w₁*(f), where w₁ is the first-layer width and w₁* the least number of non-constant first-layer neurons over networks of that architecture computing f.
- *Status.* Paper proof; the anti-concentration step is not machine-checked (Sperner's theorem is not in Lean core). Spikes 290–292 (widths 2 and 3, W = 1, 2) are consistent with it.
- *Reading.* For one-hidden-layer threshold networks, this settles the exponential codimension law stated at the top: **the complexity w*(f) of a task is the exponential rate at which networks computing it lose freedom in irrelevant inputs.** The proof's mechanism is that a neuron spread over many inputs can be frozen by those inputs, and a frozen neuron is a neuron the task does not need.

## Theorem 7 (proved on paper): the continuous-weight law, log P_u(f) ≈ −w*(f) · u log u

With real weights, counting becomes volume.

*Setting.* Draw all parameters of a [w, 1] threshold network uniformly:
- hidden a_i ∈ [−W, W]^m, b_i ∈ [−W, W]^u, t_i ∈ [−(m + u)W, (m + u)W];
- output v ∈ [−V, V]^w, t₀ ∈ [−wV, wV].

Let P_u(f) be the probability that the network computes f for every inert input. Let w*_ℝ(f) be the least number of non-constant hidden neurons in a real-weight width-w network computing f. Real weights rescale into any box, so this is the minimal one-hidden-layer threshold width (bounded by w): the atlas's own measure, with no weight-range dependence.

**Theorem 7.** For every f realisable at width w,

  **log P_u(f) = −w*_ℝ(f) · u log u + O(u),**

so log P_u(f)/(u log u) → −w*_ℝ(f). Neurons the task does not need cost nothing; each needed neuron costs a factor 1/u! (up to exponential factors), because its inert weights must lie in an ℓ₁-ball of bounded radius.

*Freezing lemma (real weights).* Let b₁, …, b_L ∈ [−W, W]^u and let I₁, …, I_L be intervals of length ≤ ℓ. If ‖b_i‖₁ > L²(ℓ + 2LW) for every i, then some y ∈ {0,1}^u has b_i·y ∉ I_i for all i.

*Proof.*
- Let B be the L × u matrix with rows b_i, and Z = {Bλ : λ ∈ [0,1]^u} its zonotope.
- *Rounding.* For z ∈ Z, the polytope {λ ∈ [0,1]^u : Bλ = z} has a vertex. A vertex has at most L fractional coordinates, since at least u − L box constraints are tight. Rounding these to 0 or 1 gives y ∈ {0,1}^u with |b_i·y − z_i| ≤ LW for all i.
- *A spread-out point.* Let μ be the uniform measure on Z within its affine hull, of dimension 1 ≤ d ≤ L.
  - The marginal density g of z_i is proportional to the (d−1)-volume of slices of Z. By Brunn's theorem, g^{1/(d−1)} is concave on its support (constant if d = 1).
  - The support is the projection of Z, an interval of length ‖b_i‖₁. Z is centrally symmetric, so g is symmetric and maximal at the centre.
  - Concavity gives g(x) ≥ g_max(1 − 2|x − c|/‖b_i‖₁)^{d−1}. Integrating, g_max ≤ d/‖b_i‖₁ ≤ L/‖b_i‖₁.
- *Avoiding the windows.* Then μ(z_i ∈ I_i ± LW) ≤ L(ℓ + 2LW)/‖b_i‖₁ < 1/L. By the union bound, some z ∈ Z has every z_i at distance > LW from I_i. Its rounding y has b_i·y ∉ I_i. ∎

*Upper bound.*
- In a network computing f, call neuron i *large* if ‖b_i‖₁ > R* := w²W(m + 2w).
- Neuron i is non-constant in x at y only if b_i·y lies in a window of length ≤ ‖a_i‖₁ ≤ mW.
- The freezing lemma (L ≤ w, ℓ = mW) gives one y* making every large neuron constant. As in Theorem 6, at least w*_ℝ(f) neurons are not large.
- Hence P_u(f) ≤ C(w, w*) · P(‖b‖₁ ≤ R*)^{w*} for b uniform on [−W, W]^u. Since vol{‖b‖₁ ≤ R} = (2R)^u/u!, this probability is ≤ (R*/W)^u/u!.
- So log P_u(f) ≤ −w* log u! + O(u) = −w* u log u + O(u).

*Lower bound.*
- Take a real network for f with w* non-constant neurons, with strict margins δ (hidden) and γ (output). Margins exist because the input set is finite.
- Perturbing each needed neuron's a_i by < δ/(4m) per entry and t_i by < δ/4, and allowing inert weights with ‖b_i‖₁ < δ/4, changes no hidden value.
- Unneeded neurons are arbitrary, provided Σ_{j unneeded} |v_j| < γ/4 and the output parameters move by < γ/4.
- This region has probability ≥ e^{−O(u)} · ((δ/2)^u/(u!(2W)^u))^{w*} (the 1/u from each threshold range is polynomial).
- So log P_u(f) ≥ −w* u log u − O(u). ∎

*Reading.*
- The discrete law (Theorem 6) and the continuous law read the same structure at two scales. With a finite weight grid, needed neurons have bounded inert *support*, and free neurons contribute a factor 2W + 1 per inert input. With real weights, needed neurons have bounded inert *ℓ₁ mass*, free neurons cost nothing, and each needed neuron costs 1/u!.
- In both cases the complexity measure is the number of neurons that must be non-constant. In the continuous case it is exactly the atlas's minimal width, with no dependence on the weight range.
- Under a uniform prior on weights, the prior mass of a task falls like (u!)^{−w*(f)}: an Occam prior on minimal width that grows super-exponentially strong as irrelevant inputs are added.
- The same structure appears in training (Spike 293): live units carry almost no inert weight. Spike 296 tests whether that is active suppression.

*Prior art (technique).* Freezing threshold gates to constants by a random assignment, with Littlewood–Offord bounding the chance that a gate stays undetermined, is the random-restriction lemma of Kane & Williams (arXiv:1511.07860, STOC 2016, Lemma 1.1), used there for threshold-circuit lower bounds. Theorem 6 applies it to inert inputs; Theorem 7 replaces Littlewood–Offord by a zonotope/Brunn argument for real weights.

*Prior art.* The lower-bound halves of Theorems 6 and 7 are the construction of Buzaglo et al. (arXiv:2402.06323, Theorem 4.3): zero the extra neurons' output weights, so a narrow teacher has prior mass ≥ Q^{−(teacher parameters)}. They give no matching upper bound and list irrelevant inputs as a limitation (their §7). The new content here is the upper bound. In every network computing f, only w − w* neurons can carry unbounded inert weight. That makes the rate exact. Valle-Pérez et al. (arXiv:1805.08522) state the simplicity bias as an upper bound P ≤ 2^{−aK̃+b} in approximate Kolmogorov complexity, a heuristic; Theorem 7 is an exact two-sided asymptotic for a specific, computable complexity.

*Numerics (Spike 297, P480).* Monte Carlo at m = 2 confirms the mechanism. XOR networks keep both neurons' inert mass bounded; AND networks have one free neuron whose inert mass grows like u/2. The −w* ln u rate itself is not visible at u ≤ 6: the pre-registered slope test was refuted, because the O(u) term and 1/u margin corrections dominate there.

*Numerics (Spike 300, P481).* With adaptive importance sampling (ℓ₁-balls scaled to each neuron's margin, with exact Irwin–Hall volumes), the AND increments at u = 9…16 fall like −ln u: slope −0.94 ± 0.23, with P_16 ≈ e^{−47}. The XOR estimates were too heavy-tailed to test the −2 ln u rate. *Spike 301 (P484)* added Russian roulette on relevant draws, tilted toward large margins. Two seeds agree in every cell, and XOR's increments fall with slope −2.08 ± 0.35. So the (u!)^{−w*} law is seen for w* = 1 and w* = 2.

*Status.* Paper proof, not machine-checked (it uses Brunn's theorem). The freezing lemma also gives a Sperner-free proof of Theorem 6 (with B* = w²W(m + 2w)), since an integer vector's support is at most its ℓ₁ mass.

## Conjecture 8 → Theorem 8: the law for ReLU networks (proof outline below)

*Setting.* One-hidden-layer ReLU networks g(x, y) = Σ_i v_i σ(a_i·x + b_i·y − t_i) + c with real parameters drawn uniformly from a box (t_i ∈ [−(m + u)W, (m + u)W]). The network computes f if g ≥ 1 where f = 1 and g ≤ −1 where f = 0, for every y.

*What transfers.*
- Theorem 7's freezing lemma applies unchanged. A unit is *kinked* over the cube {0,1}^m at y only if its pre-activation shift b_i·y lies in a window of length ≤ ‖a_i‖₁ ≤ mW.
- So one y* takes every unit with inert ℓ₁ mass > R* outside its window: off (constant 0) or fully on (linear in x).

*What does not.*
- A fully-on unit is not constant. Its inert weights enter the output linearly. So computing f for every y also constrains the *combined* inert vector Σ_{on units} v_i b_i to stay in a bounded ℓ₁-ball, a single 1/u! factor however many on-units share it.
- Always-off units are free: their thresholds can sit above m + ‖b_i‖₁, which has probability Θ(1) under t_i's u-scaled range.

*Conjecture 8.* log P_u(f) = −(κ(f) + λ(f)) · u log u + O(u). Here κ(f) is the least number of kinked units, and λ(f) ∈ {0, 1} records whether a non-zero linear part is needed, both taken over width-w ReLU networks computing f.
- The lower bound follows the margin construction of Theorem 7: off units are free, kinked units and the combined linear part each cost one ℓ₁-ball.
- The missing step is the upper bound for the linear part. It needs to show that a large combined inert vector of the units frozen on at y* is incompatible with computing f near y*.
- Consequence if true: in ReLU networks, a linearly separable task with enough width (κ = 0, λ = 1) pays one 1/u! factor, like a single needed threshold neuron. Parity pays one per kink it needs.
- *Partial progress on the linear part (2026-12-27).*
  - Computing f for every y forces inf_y g(x₁, y) − sup_y g(x₀, y) ≥ 2 for every x₁ ∈ f⁻¹(1) and x₀ ∈ f⁻¹(0).
  - So any inert dependence c·y that is common to every x is bounded in ℓ₁ by the network's range over x, which is O(wVmW) with output weights in [−V, V]. Large thresholds cannot absorb it, because they shift both classes equally.
  - This bounds the combined inert vector of units that are on for every (x, y). What is missing: units frozen at the freezing point y* need not stay frozen for every y, so the decomposition into kinked, off and linear units is only local.

### Theorem 8 (proved on paper, full version, 2026-12-27)

*Setting.*
- g(x, y) = Σ_{i≤w} v_i σ(z_i) + c₀, with z_i = a_i·x + b_i·y − t_i and σ = ReLU.
- Uniform prior: a_i ∈ [−W, W]^m, b_i ∈ [−W, W]^u, t_i ∈ [−(m + u)W, (m + u)W], v_i ∈ [−V, V], c₀ ∈ [−C₀, C₀].
- The network *computes f with margin μ* if g ≥ μ on f⁻¹(1) and g ≤ −μ on f⁻¹(0), for every y.
- At a fixed y, a unit is *kinked* if z_i changes sign over the cube; otherwise it is *on* or *off*.
- κλ_μ(f) = min over networks computing f with margin μ of (#kinked + [the on-units' combined x-part Σ_on v_i a_i·x is not identically 0]).

**Theorem 8.** For non-constant f,

  −κλ₁(f) ≤ lim inf log P_u(f)/(u log u) ≤ lim sup log P_u(f)/(u log u) ≤ −κλ_{1/2}(f),

where P_u(f) is the probability of computing f with margin 1. The bounds coincide whenever κλ₁(f) = κλ_{1/2}(f), i.e. when the minimal structure does not depend on the margin (for instance when V and C₀ are large compared with what f needs).

*Lower bound.*
- Take a minimiser for margin 1 and make its margins strict by a small perturbation.
- Kinked units: small balls on a_i and t_i, and inert ℓ₁-balls of radius δ; each ℓ₁-ball costs (δ/W)^u/u!.
- On units: they stay on for every y if t_i ≤ min a_i·x − ‖b_i‖₁ − δ, and the combined inert vector c = Σ_on v_i b_i must lie in a ball of radius δ/2. Given the other on units' b, that confines one on unit's b to a ball, so one 1/u! factor for the whole linear part.
- Off units are free: t_i > max a_i·x + ‖b_i‖₁ holds with probability Θ(1) under the u-scaled threshold range.
- Hence P_u ≥ e^{−O(u)}(u!)^{−κλ₁}.

*Upper bound.* Fix R* (chosen below) and call unit i *large* if ‖b_i‖₁ > R*; let L ≤ w be the number of large units, ℓ = mW, and D_i = ‖b_i‖₁/(8L²).
1. **A deep freezing point.** Let Z be the zonotope of (b_i·y)_{i large} and μ the uniform measure on Z.
   - By Brunn's theorem (as in Theorem 7), μ(z_i is within D_i + LW of window_i) ≤ L(ℓ + 2D_i + 2LW)/‖b_i‖₁ ≤ L(ℓ + 2LW)/R* + 1/(4L).
   - Summed over i this is < 1 once R* > (4/3)L²(ℓ + 2LW). Rounding a good z gives y* with dist(b_i·y*, window_i) ≥ D_i for every large i.
   - Large units are on (ON) or off (OFF) at y*. The others are SMALL.
2. **A frozen region.** Let Y* = {y : |b_i·(y − y*)| < D_i for every large i}; on Y* every large unit keeps its status for every x. For y ∈ Y*:
   g(x, y) − g(x, y*) = c·(y − y*) + s(x, y), where c = Σ_{ON} v_i b_i and |s| ≤ S := V·Σ_{SMALL} ‖b_i‖₁ ≤ wVR*, since σ is 1-Lipschitz.
3. **Range bound.** For x₁ ∈ f⁻¹(1), x₀ ∈ f⁻¹(0) and y, y′ ∈ Y*:
   c·(y − y′) ≤ g(x₁, y*) − g(x₀, y*) − 2 + 2S ≤ Σ_i |v_i|·‖a_i‖₁ + 2S ≤ wVmW + 2S =: B.
4. **Random flips.**
   - Let E₊ (E₋) be the coordinates whose flip from y* raises (lowers) c·y by |c_k|. Flip each coordinate of E₊ independently with probability q = 1/(16L²).
   - Then X = c·(y − y*) has mean q·Σ_{E₊}|c_k| and variance ≤ q·LVW·‖c‖₁.
   - Each large unit's Δ_i = b_i·(y − y*) has |mean| ≤ q‖b_i‖₁ = D_i/2 and variance ≤ qW‖b_i‖₁. By Chebyshev, P(|Δ_i| ≥ D_i) ≤ 16WL²/‖b_i‖₁, so P(y ∉ Y*) ≤ 16WL³/R* ≤ 1/4 once R* ≥ 64WL³.
   - With probability ≥ 1/2, y ∈ Y* and X ≥ q·Σ_{E₊}|c_k| − 2√(qLVW‖c‖₁). Likewise for E₋.
   - With step 3: q‖c‖₁ − 4√(qLVW‖c‖₁) ≤ B. Hence ‖c‖₁ ≤ C(m, W, V, w) := ((4√(qLVW) + √(16qLVW + 4qB))/(2q))².
5. **Counting constraints.** At y* the network computes f with margin 1; its kinked units are SMALL; its on units are ON ∪ (SMALL units on at y*). Choose ε = 1/(4LmW).
   - (a) Some SMALL unit is on at y*. It carries a bounded ℓ₁ constraint in addition to the kinked ones.
   - (b) All on units are large, and some on unit has |v_{i₀}| ≥ ε. Given the others, b_{i₀} lies in an ℓ₁-ball of radius C/ε, a factor (2C/(εW))^u/u!.
   - (c) All on units are large with |v_i| < ε. Their combined x-part varies by < LεmW ≤ 1/4 over the cube. Deleting it gives a network at y* that computes f with margin 1/2 and has no on-part, so #kinked ≥ κλ_{1/2}(f).
   - In cases (a) and (b), #kinked + 1 ≥ κλ₁(f) ≥ κλ_{1/2}(f). In every case at least κλ_{1/2}(f) independent bounded-ℓ₁ constraints hold.
6. **Volume.** There are finitely many case choices (which units are large, ON or OFF, which case, which i₀), each contributing e^{O(u)}(u!)^{−κλ_{1/2}}. ∎

*Status.* Paper proof in full; it uses Brunn's theorem through step 1, as Theorem 7 does. Not machine-checked.

*Numerics (Spike 305, P487).* Not confirmed. Under a prior wide enough for margin-1 XOR (|v| ≤ 8), AND's increments are flat at u ≤ 16 (slope +0.36 ± 0.49 against −1). The needed unit's ℓ₁-ball radius slack/|v| reaches about 15, so the 1/u! regime starts only at u ≫ 15, out of range for exhaustive inert checking. XOR falls faster than AND, and the constant task is flat. *Spike 307 (P488)* repeated the test with a small-slack prior (radius ≤ 3). AND's increments were still flat (slope +1.01 ± 0.73). The limit is estimator precision, since a −1 slope changes the increments by only 0.58 over u = 9…16, not the radius. Theorem 8 remains numerically unconfirmed.

## Training (Spike 293, P473)

Does gradient descent find what counting predicts? Width-8 tanh networks were trained on the 221 atlas tasks with w* = 1, 2, 3, with 4 inert inputs.
- Single-unit-ablation live width orders exactly by w* (means 0.89, 2.56, 3.11) and equals w* in 54.7% of runs, missing mostly by +1.
- Live units carry almost no inert weight: median ‖w_inert‖/‖w_rel‖ is 3.5·10⁻⁴, against 0.09 for dead units.

So training reproduces the order the counting measure puts on tasks, and the "no inert weight on needed neurons" structure of Theorems 3–6. It reaches the counting measure's minimal-width choice only about half the time.

**Spike 296 (P476).** The suppression is active. Live units' inert weights end at under 1% of their initial size, while dead units keep about half, at u = 4 and u = 6. Weight decay (λ = 10⁻³) shrinks everything further but does not move the minimal-width hit rate (57–62% in every cell).

## Evidence (Spike 290, P465)

| m | w* | slope log₃(N_U/N_{U−2})/2 | predicted limit |
|---|---|---|---|
| 2, 3 | 0 | 2.26 | 2 |
| 2, 3 | 1 | 1.116–1.121 | 1 |
| 2, 3 | 2 | **0.000**, i.e. counts constant in u (16 for XOR; 32 or 72 at m = 3) | 0 |

The excess over the limit at w* = 0 and 1 comes from the polynomial threshold factors. The ratios N_{u+1}/N_u fall steadily toward 3 (w* = 1) and 9 (w* = 0): 3.78, 3.62, 3.52, 3.45, 3.39 for an m = 2 threshold function.

## Width 3 (Spike 292, P468)

**Correction (Spike 302, P483).** Exact constancy does *not* extend to width 3 in general. At m = 4, 160 of 39,552 three-neuron tasks (0.4%) absorb inert weights. Witness: f = [x₁+x₂ = x₃+x₄] ∧ [Σx ≤ 3], where n₂ ∧ ¬n₃ confines n₁ = [Σx + y ≤ 3] to a slice on which Σx is even, so the unit inert shift is invisible. The exponential law is unaffected.

**Proposition 11 (exact absorption criterion; proved).** Take a unit-weight network computing f in which neuron i is the only neuron with a non-zero weight on inert coordinate k. Let Piv_i = {x : flipping h_i(x), with the other hidden values fixed, changes the output}.
- Weight b_ik = −1 is compatible with computing f iff the level set {x : a_i·x = t_i} misses Piv_i.
- Weight b_ik = +1 is compatible iff the level set {x : a_i·x = t_i − 1} misses Piv_i.

*Proof.* Setting y_k = 1, with the other inert inputs held at a fixed value, shifts only neuron i's effective threshold by one. So h_i changes exactly on the stated level set, and nothing else changes. The output is unchanged iff those points are not pivotal for i. ∎

- At width 2, with both neurons relevant, Piv_i is (up to complementation) the other neuron's half-space. The walk lemma forces the level set to meet it, which is Theorem 3's mechanism.
- In the width-3 witness, Piv₁ = {x₁ + x₂ = x₃ + x₄} and the level set {Σx = 3} misses it, because Σx is even on the slice.
- Absorbing tasks are therefore exactly those admitting a network in which some needed neuron's pivotal region avoids one of its two boundary level sets. This covers inert coordinates carried by a single neuron; coordinates shared by several neurons need the joint version.

**Proposition 11′ (joint criterion, any W, shared coordinates; proved).** Fix an inert coordinate k, and fix all other inert inputs at some value y₋ₖ. Let K = {j : b_jk ≠ 0}. For each x, let D(x) ⊆ K be the set of neurons whose value changes when y_k goes from 0 to 1. For b_jk > 0 these are the neurons with a_j·x + b_j·y₋ₖ ∈ [t_j − b_jk, t_j − 1]; for b_jk < 0, the neurons with a_j·x + b_j·y₋ₖ ∈ [t_j, t_j − b_jk − 1]. The network computes f at both values of y_k iff, for every x, the output is unchanged when all neurons of D(x) are flipped at once. Proposition 11 is the case |K| = 1, W = 1.

*Proof.* At fixed x and y₋ₖ, changing y_k changes h_j exactly for j ∈ D(x), so the output stays f(x) iff flipping D(x) leaves it unchanged. ∎



At width 3 the rates are 3, 2, 1, 0 for w* = 0…3, with a worst deviation of 0.69 at U = 2. All 26 tasks needing three neurons at m = 3 have counts exactly independent of u; parity has 672 at u = 0, 1, 2.

**Conjecture (general width).** In a [w, 1] network with W = 1, a task that needs all w neurons admits no inert weights. It is supported exactly at widths 2 (proved, Theorem 3) and 3.

## Theorem 12 (proved on paper; checked on 19 exact counts): the exact XOR count on every weight grid

**Setting.** [2, 1] threshold networks as in Theorems 4–6: hidden units h_j = [α_j·x + β_j·y ≥ t_j] with α_j ∈ [−W, W]², β_j ∈ [−W, W]^u, t_j ∈ [−nW, nW + 1] (n = 2 + u), and output [v₁h₁ + v₂h₂ ≥ t₀] with v ∈ {−1, 0, 1}², t₀ ∈ [−2, 3]. Let N_u(W) be the number of networks computing x₁ ⊕ x₂ for every inert input y ∈ {0,1}^u.

**Theorem 12.**

  N_u(W) = 16 · S_W(u)²,  S_W(u) = Σ_{a₁, a₂ = 1}^{W}  Σ_{p + n = min(a₁, a₂) − 1}  C_{p,n}(u),

where C_{p,n}(u) = Σ_{i, j ≥ 0} C(u, i) C(u − i, j) C(p, i) C(n, j) is the number of integer vectors β whose positive entries sum to at most p and whose negative entries sum to at least −n.

Consequences:
- S_W is a polynomial in u of degree exactly W − 1 (from a₁ = a₂ = W).
- S_1 = 1, S_2 = 5 + 2u, S_3 = 2(u² + 5u + 7), S_4 = (4u³ + 30u² + 86u + 90)/3. So N_u = 16, (20 + 8u)², (8(u² + 5u + 7))², …

**Proof.**
1. *The output gate is an AND or OR of literals of both units.* A threshold gate of two bits is a constant, a literal, an AND/OR of two literals; XOR and XNOR are not threshold gates. If the gate reads at most one unit, then on the slice y = 0 the network is a single threshold function equal to XOR, which is impossible. Each of the 8 AND/OR literal gates is realised by exactly one (v, t₀).
2. *Slice y = 0.* Take an AND gate ℓ_a ∧ ℓ_b (the OR case reduces to it: by De Morgan the complemented literals AND to XNOR, and negating x₁ turns XNOR into XOR). Both literals contain the on-set {01, 10}, and are threshold functions of x; their AND excludes 00 and 11; and neither literal can be the constant 1 (the other would equal XOR). So {ℓ_a, ℓ_b} restricted to y = 0 is {OR, NAND}, in one of two role assignments.
3. *No compensation: each literal keeps its slice-0 table on every slice.* Write the NAND-type literal as [γ·x + δ·y ≥ s] (a negated threshold unit is again of this form). From its slice-0 table, γ₁, γ₂ < 0. It must be 1 at (01, y) for every y, so γ₂ + δ·y ≥ s, hence δ·y > s and it is also 1 at (00, y). The AND then forces the OR-type literal to be 0 at (00, y). Symmetrically, the OR-type literal has positive relevant weights and is 1 at (01, y), hence 1 at (11, y), which forces the NAND-type literal to be 0 at (11, y). So both literals are the same 2-input function on every slice, and the two units can be counted independently.
4. *Counting one unit.* A unit whose table is OR on every slice has α₁, α₂ ≥ t ≥ 1. With P = the sum of the positive entries of β and −Nn the sum of the negative ones, its conditions are P ≤ t − 1 =: p and Nn ≤ min(α₁, α₂) − t =: n. So p + n = min(α) − 1, there are min(α) thresholds, and C_{p,n}(u) inert vectors for each (the bound |β_i| ≤ W never binds, since p, n ≤ W − 1). The same count S_W(u) holds for each of the tables AND, NAND, NOR and the one-point tables x₁¬x₂, ¬x₁x₂, by negating inputs or the whole unit (the threshold range is symmetric under t ↦ 1 − t).
5. *Total.* 8 gates × 2 role assignments × S_W(u)² = 16 S_W(u)². ∎

**Checks.**
- The formula reproduces all 13 previously counted XOR cells: W = 1, 2, 3 at u = 0…3 (Spikes 290, 291, 312) and W = 2 at u = 4.
- It predicted 6 new cells exactly, committed before they were counted: W = 3, u = 4, and W = 4, u = 0…4 (Spike 314, HELD ×4).

**What it says (leap L2's crossover, exact).**
- *Fixed resolution.* The inert headroom of a needed unit is a *polynomial* in u, of degree W − 1, the unit's weight budget. On a grid the razor against a needed unit is polynomial, and the exponential rate of Theorem 6 comes only from free units.
- *Continuum limit.* Rescale weights by 1/W and let W → ∞. Then C(p, i) C(n, j) → p^i n^j / (i! j!), so the top terms of C_{p,n} become Σ_{i+j=u} C(u, i) p^i n^j / (i! j!). That is the volume of {β ∈ ℝ^u : P ≤ p, Nn ≤ n}, which gives Theorem 7's factorial law.
- *Crossover.* Degree W − 1 against dimension u: a grid of resolution 1/W behaves like continuous weights while u ≲ W, and polynomially beyond. This is L2's u* ∝ resolution, as an exact formula.

## Proposition 13 (proved on paper; matches Spike 309): an atom at zero makes the razor exponential

**Setting.** As in Theorem 7 (real weights, uniform priors on relevant weights and thresholds), but each inert weight is 0 with probability q and otherwise U[−1, 1] (spike-and-slab).

**Proposition 13.** For f realisable at width w with minimal width w*,

  log P_u(f) = w*·u·log q + O(√u),  so D(u) = log P_u − log P_{u−1} → w*·log q, with D(u) − w*·log q of order u^{−1/2} and positive.

**Proof sketch.**
- A free unit accepts any inert vector, so it costs nothing.
- Take a needed unit with margins (p, n), the slack above and below its threshold on the relevant rows. If k of its u inert weights are non-zero, they must satisfy P ≤ p and Nn ≤ n. The probability of that is V_k ≤ c^k / k! for a constant c depending on (p, n) (the ℓ₁-volume of Theorem 7).
- So the unit is admissible with probability Σ_k C(u, k) q^{u−k} (1−q)^k V_k = q^u Σ_k C(u, k) (y^k / k!)(1 + o(1))^k with y = c(1 − q)/q.
- The sum is exp(2√(uy) + O(log u)): its largest terms sit at k ≈ √(uy).
- Averaging over the relevant parameters keeps the form, because the margins have a density bounded away from 0 near any interior realising network (as in Theorem 7). Multiplying over the w* needed units gives the claim.

**Check (Spike 309, P491).**
- Predicted: D → log ½ = −0.69 (AND) and 2 log ½ = −1.39 (XOR), approached from above.
- Measured mean D over u = 9…16: −0.63 and −1.23, both above the limit as predicted.
- Measured slopes on ln u: −0.05 and −0.15, against −1 and −2 under the uniform prior.

**Reading.** Under a prior with an atom, a needed unit pays log(1/q) per irrelevant input: the cost of one "off" bit, i.e. MDL scaling. Under a density prior it pays about log u (Theorem 7). The razor's class is decided by whether the prior's support has an atom at zero, not by the architecture. This is the content of leaps L2 and L5 combined. A Laplace prior has a density, so Proposition 13 does not apply to it, and it should behave like Theorem 7. That is an untested consequence.

## Proposition 14 (capacity law; proved on paper given the capacity bound, checked exhaustively at u ≤ 3): gauge capacity is the degree of the count

**Setting.** Any architecture in this document with a finite weight grid; f fixed. Say f has *capacity c* if every network computing f (at every u) has at most c non-zero inert weights, counted over all units and inert coordinates.

**Proposition 14.** If f has capacity c, then

  N_u(f) = Σ_{k=0}^{c} C(u, k)·Δ_k(f),

where Δ_k(f) is the number of networks at u = k whose k inert coordinates each carry at least one non-zero weight. So N_u(f) is a polynomial of degree ≤ c in u.

**Proof.** Classify networks at size u by the set K ⊆ {1…u} of inert coordinates that carry a non-zero weight; |K| ≤ c. Deleting the other coordinates gives a bijection between the networks with support exactly K and the networks at size |K| with full support. This works because a coordinate whose weights are all zero changes no pre-activation, and the threshold ranges are only widened by extra coordinates. That class is counted by Δ_{|K|}. Summing over K gives the formula. ∎

**Instances (m = 4, width 3, unit weights; Spikes 302, 313, 317).**
- Parity-gap tasks have capacity 1. The third neuron's gap is one missing pre-activation value. Two inert weights of the same sign overrun it, and opposite signs would need slack on both sides of the cut. The two slice neurons have zero margin on both sides, so they absorb nothing (Proposition 11′). Hence N_u = 384 + 96u, confirmed at u = 3 (672 for all 96 tasks).
- Weight-2 tasks have capacity 2 (the two neurons that jointly emulate the weight 2 each carry one unit of slack): N_u = 7,488 + 1,968u + 192·C(u, 2), confirmed at u = 3 (13,968 for all 64 tasks).
- Non-absorbing tasks have capacity 0: N_u = N₀ (Theorem 3's phenomenon at width 3).

The capacity bounds for all 160 absorbing tasks, and for 408 sampled non-absorbing tasks, are now **proved for every u by exhaustive computation**: Theorem 15's slack-region enumeration gives F = (384, 96, 0, …), (7,488, 1,968, 192, 0, …) and (N₀, 0, …) respectively (Spike 323, P505). A human-readable proof of the weight-2 bound is still open.

**What it says (leap L6).** A task's *gauge capacity*, the number of irrelevant weights it lets a minimal network carry for free, is a well-defined integer. It is read off as the degree of the task's count in u. It separates tasks that every size measure puts together: all three classes above have w* = 3.

## Theorem 15 (proved; the slack-region theorem): every grid count is a subset-sum count of slack regions

**Setting.** [w, 1] threshold networks with hidden weights in [−W, W] and a fixed output gate family; f : {0,1}^m → {0,1} such that every hidden unit is needed (no network computing f has a unit that is constant over x on the slice y = 0). A *relevant configuration* c is everything except the inert weights: the relevant weights α_j, thresholds t_j and the output gate. Its **slack region** is

  A(c) = { s ∈ ℤ^w : the network c with every pre-activation shifted by s_j computes f on the relevant inputs }.

Inert coordinate i contributes a vector v_i = (β_{1i}, …, β_{wi}) ∈ [−W, W]^w.

**Theorem 15.**
1. A network computes f on every inert slice iff every subset sum Σ_{i∈Y} v_i (Y ⊆ {1…u}) lies in A(c). Hence

  N_u(f) = Σ_c Φ_{A(c)}(u),  Φ_A(u) = #{(v₁,…,v_u) ∈ ([−W,W]^w)^u : all 2^u subset sums lie in A}.

2. (Newton positivity.) N_u(f) = Σ_k C(u, k)·F_k(f), where F_k(f) ≥ 0 counts the configurations with k inert vectors, all non-zero, whose subset sums lie in A(c).
3. (Degree = capacity.) Each A(c) is finite, because shifting a needed unit far enough makes it constant. So F_k = 0 for k > κ(f) := max_c κ(A(c)), where κ(A) is the largest number of non-zero vectors of [−W, W]^w whose subset sums all lie in A. N_u(f) is a polynomial of degree exactly κ(f).
4. (Box case.) If A(c) = Π_j [−n_j, p_j] is a box, then Φ_{A(c)}(u) = Π_j C_{p_j, n_j}(u). Theorem 12 is the case where every slack region of an XOR network is a box.

**Proof.**
- (1) Inert inputs enter unit j only through the shift β_j·y = Σ_{i∈Y} β_{ji}, where Y is the set of active inert inputs. So the network computes f at slice y iff the shift vector lies in A(c).
- (2) Classify by the support K of non-zero inert vectors, as in Proposition 14.
- (3) A(c) is finite since every unit is needed. Hence κ(A) is bounded by the total extent of A along the coordinate axes.
- (4) For a box, the condition separates into coordinates. Per coordinate, all subset sums lie in [−n, p] iff the positive parts sum to ≤ p and the negative parts to ≥ −n; C_{p,n} counts such vectors. ∎

**What it unifies.**
- *Compensation* (Spike 316) is exactly the non-box part of A(c). For an AND gate, A(c) = {(s_a, s_b) : T_a(s_a) ∧ T_b(s_b) = f}, a union of boxes. Its non-box points are masked flips.
- *Gauge capacity* (Proposition 14) is κ.
- *Free units* (Theorem 6): a constant unit's slack region contains a whole coordinate line, so κ = ∞ and growth is exponential.
- *Continuous weights* (Theorem 7): Φ becomes the volume of inert vectors whose zonotope of subset sums fits in A, which is the Brunn/zonotope argument.

**Algorithm.** N_u(f) can be computed in time independent of 2^u. Group units by their *table trajectory* s ↦ T(s), build each A(c) once, and count Φ_A by a dynamic programme over the set of attained subset sums (`experiments/spike321.py`). It reproduces every counted [2,1] cell tried before registration: XOR at W = 2; m = 3 at W = 2, u ≤ 4; and the compensating classes f = 6, 25, 27 at W = 3, u ≤ 4.

## Proposition 16 (capacity is a cube dimension; the shapes behind capacities 1 and 2)

**Definition.** A *Hilbert cube* of dimension k anchored at 0 is a set {Σ_{i∈S} v_i : S ⊆ {1…k}} with non-zero generators v_i. By Theorem 15, the capacity of a slack region is

  κ(A) = the largest k such that A contains a k-dimensional Hilbert cube anchored at 0 with generators in [−W, W]^w,

and the capacity of a task is the largest κ(A(c)) over its configurations.

**The shapes (m = 4, width 3, unit weights; from the exhaustive enumeration of Spike 323, f = 383, 12659 for weight-2 and f = 2450, 33377 for parity gap).**
- Parity-gap tasks: every configuration's slack region is a single point or a segment {0, e}. Of the 384 configurations, 96 have e ∈ {−1,0,1}³, a one-dimensional cube, so κ = 1. This is the "one missing pre-activation value".
- Weight-2 tasks: of the 7,488 configurations, 3,072 regions are points, 4,320 are segments, and 96 are **parallelograms** {0, a, b, a + b}. For f = 383, a = (0, 1, 0) and b = (1, 0, −1).
  - The generator b moves two units in opposite directions at once. These are the two neurons that jointly emulate the weight 2, and they can trade one unit of threshold between them without changing the output. That is a two-unit gauge direction.
  - The generator a is an independent one-unit slack.
  - The parallelogram is a two-dimensional cube, so κ = 2. No three non-zero vectors fit, since any three drawn from {a, b, a + b} have a subset sum outside the region.
- Counts check: F₁ = 1,680·1 + 96·3 = 1,968, where the 1,680 are the segments whose endpoint is a valid unit-weight vector; F₂ = 96·2 = 192, the ordered pairs (a, b) and (b, a).

**Reading.** Capacity 2 comes from a correlated, two-unit gauge move. That is a qualitatively different source of hidden capacity from a single unit's slack, and only networks that split one large weight across several units have it. The computation fixes the shapes for all 160 absorbers. Explaining from first principles which tasks have which shapes is open.

## Theorem 17 (proved on paper for one needed unit; confirmed numerically in every regime, Spikes 336 and 338): the razor-tail theorem

Theorems 7 and 13 use priors of bounded support. A threshold unit is invariant under rescaling its incoming weights and threshold by s > 0, so with an unbounded prior the active weights can grow and make room for the inert ones. The cost of irrelevant inputs is then set by the prior's tail, not only by its density at 0.

**Setting.**
- One threshold unit h = 1[θ·(x, 1) + v·y ≥ 0] must compute a non-constant f: {0,1}^m → {0,1} for every y ∈ {0,1}^u.
- θ ∈ ℝ^{m+1} are the active parameters (weights and bias); v ∈ ℝ^u are the inert weights.
- θ_j are i.i.d. with density p_a; v_i are i.i.d. symmetric with a bounded density p_v, continuous and positive at 0, with E|v| < ∞.
- For θ in the cone C_f of parameters computing f, let μ₊(θ) = min_{f(x)=1} θ·(x,1) and μ₋(θ) = min_{f(x)=0} (−θ·(x,1)). Both are positively homogeneous of degree 1.
- The unit is correct for all y iff Σ v_i⁻ ≤ μ₊ and Σ v_i⁺ < μ₋. Hence

  P_u = E[ 1_{C_f}(θ) · G_u(μ₋(θ), μ₊(θ)) ],  G_u(A, B) = P(Σ v_i⁺ ≤ A, Σ v_i⁻ ≤ B).

**Small-ball bounds.** vol{v ∈ ℝ^u : Σ v⁺ ≤ A, Σ v⁻ ≤ B} = Σ_k C(u,k) A^k B^{u−k}/(k!(u−k)!) = (1/u!) Σ_k C(u,k)² A^k B^{u−k}. Since C(u,k) ≤ C(u,k)² ≤ 2^u C(u,k), this volume lies between (A + B)^u/u! and (2(A + B))^u/u!. Hence G_u ≤ (2‖p_v‖_∞(A+B))^u/u!. For A + B = o(u/log u), most of that volume lies in a cube [−δ, δ]^u for any fixed δ (the coordinates of a uniform point of the region are spacings of order (A+B)/u), so G_u ≥ ((p_v(0) − ε)(A+B))^u/u! · e^{−o(u)}. Also G_u(A, B) ≥ 1 − 2u E|v|/min(A, B) (Markov), so G_u ≥ ½ once min(A, B) ≥ 4u E|v|.

**Theorem 17.** Write s = ‖θ‖. Then, as u → ∞:
1. *Bounded support* (p_a supported in [−R, R]): −log P_u = u log u + O(u).
2. *Light tails*, log p_a(x) = −c|x|^β (1 + o(1)) with β > 1: **−log P_u = (1 − 1/β)·u log u + O(u).** The Gaussian prior (β = 2) pays half the bounded-support razor.
3. *Exponential tails* (β = 1, e.g. Laplace): −log P_u = Θ(u). The razor is exponential, as with an atom at zero, without any atom.
4. *Stretched tails* (0 < β < 1): −log P_u = Θ(u^β).
5. *Polynomial tails* (p_a(x) ≍ |x|^{−1−α}): −log P_u = Θ(log u).

*Proof.*
- *Upper bounds.*
  - μ₋ + μ₊ ≤ L s with L = 2√(m+1), so P_u ≤ E[min(1, (C s)^u/u!)] with C = 2L‖p_v‖_∞.
  - Case 1: s ≤ R√(m+1), so P_u ≤ (C')^u/u!.
  - Cases 2–4: split at s = εu. For s ≤ εu, (Cεu)^u/u! ≤ (Ceε)^u, which is e^{−Ω(u)} for small ε. For s > εu, P(s > εu) ≤ e^{−c'(εu)^β}.
    - In case 2 the sharper bound is the Laplace integral: sup_r [−c r^β + u log(C r)] − log u! is attained at r^β = u/(cβ), giving −(1 − 1/β) u log u + O(u).
    - In cases 3 and 4 the two pieces give Ω(u) and Ω(u^β).
  - Case 5: the same split gives P_u ≤ e^{−Ω(u)} + P(s > εu) = e^{−Ω(u)} + O((εu)^{−α}), so −log P_u ≥ α log u − O(1).
- *Lower bounds.*
  - Fix an open subcone K ⊂ C_f, bounded away from its boundary, on which μ₋, μ₊ ≥ κ s.
  - *Case 2:* restrict to θ ∈ K with s ∈ [r, 2r], r = (u/(cβ))^{1/β}. This has probability e^{−c(2r)^β(1+o(1)) + O(log r)} = e^{−O(u)}. There r ≪ u/log u, so G_u ≥ ((p_v(0) − ε)·2κr)^u/u!·e^{−o(u)}. Multiplying gives −(1 − 1/β) u log u − O(u).
  - *Case 1:* the same with s of order 1.
  - *Cases 3–5:* take s ∈ [Ku, 2Ku] with K ≥ 4E|v|/κ, so G_u ≥ ½. The prior cost of that shell is e^{−O(u)}, e^{−O(u^β)}, or u^{−O(1)}. ∎

*Constants.* In case 5 the constant is the number of coordinates of θ that must be large together. For f = AND at m = 2 all three must be, so −log P_u ≈ 3α log u. With E|v| < ∞ the shell is s ≈ u.

**Numerics (Spikes 336, 338; P518, P521).** For one AND unit with Laplace inert weights, exact quadrature to u = 256 gives the following. Laplace has L/u → 1.53. Cauchy adds +2.13 per doubling, against 3 ln 2. With c fixed at 1, ¾ and ½, the u = 256 forecasts held to within 0.04–0.29 nats. The free-fit c is 0.999, 0.748 and 0.494. The two-point statistic registered in Spike 336 missed the light-tailed values, because of a b·log u correction with b ≈ 2–3.

**Corollary 17a (networks without compensation).** In a [w, 1] network whose needed units have box slack regions (Theorem 15: no masked flips), each needed unit has its own scale. The bounds multiply: the cost is w*·(1 − 1/β)·u log u + O(u) in case 2, and likewise w*× the other rates.

**Conjecture 17b.** The same holds for every f with w* needed units. The upper bound needs Theorem 7's freezing argument with the unit scales left free, which is not done.

**What it changes.**
- *P501 and P502* ("a density, however peaked, only rescales the factorial razor") are correct for the truncated Laplace priors they measured. The general reading in Proposition 13 ("A Laplace prior … should behave like Theorem 7") holds only for bounded support. Untruncated Laplace gives an exponential razor (case 3).
- The atom-versus-density dichotomy is the bounded-support slice of a classification by tail: bounded, light (β > 1), exponential, stretched, polynomial.
- For random-feature or Bayesian readings of networks with Gaussian initialisation, the relevant exponent is ½ per needed unit, not 1.

**Mechanism and prior art.** For a scale-invariant unit only the direction θ/‖θ‖ matters. The prior's effect is its angular projection ∫ s^{d−1} p(sω) ds. For an i.i.d. heavy-tailed prior, large vectors point along a few coordinates; this is asymptotic independence in extreme-value theory, where the spectral measure sits on the axes (Meyer & Wintenberger, arXiv:1907.00686). So irrelevant inputs are cheap. The light-tailed rate (1 − 1/β) is a Laplace-integral trade-off between the scale's tail and the small-ball volume, of order (A+B)^u/u! up to e^{O(u)}. We did not find it in the Bayesian-sparsity literature we read (Castillo et al. 2012, 2015), whose priors act on coordinates, not on scale-invariant units.

## Reading

- **Formulas** (P458): the count is polynomial in u, with degree s − 1 − L(f). Complexity is the *degree* deficit.
- **Threshold networks** (this note): the count is exponential in u, with rate (w − w*(f)) log 3. Complexity is the *exponential-rate* deficit.

In both models, a uniform measure over programs with many inert inputs is an exact Occam prior on that model's complexity. For networks, every extra neuron a task needs costs a factor 3^{−u}. This gives an explicit counting mechanism for an Occam pull toward minimal width, the quantity semplex's atlas tabulates. It is a statement about counting measures, not about gradient training.
