# Leaps: six conjectures beyond the codimension laws

**Date:** 2026-12-27 · **Status:** conjectures, deliberately ahead of proof. Each has a falsifiable prediction; tested ones say so.

The codimension laws (Theorems 1–10, `research/CODIMENSION_THEOREM.md`, `research/NETWORK_CODIMENSION.md`) are the launchpad, not the destination. They say that the volume of programs computing a task falls, as irrelevant inputs are added, at a rate fixed by the task's complexity. The leaps below ask what follows if that volume law is the *real* engine of simplicity, rather than a curiosity about inert variables.

---

## L1. Irrelevance-induced Occam: dummy inputs make learners simpler

**Conjecture.** Padding a task with irrelevant input dimensions pushes gradient-trained networks toward the minimal circuit, monotonically in the number of dummy dimensions u, until optimisation itself fails.

**Why it would matter.**
- Irrelevant features are normally treated as noise that hurts learning.
- The volume laws say the opposite about *which solution* is found: the measure of a solution with k surplus units relative to the minimal one shrinks like (u!)^{−k} (real weights) or (2W+1)^{−ku} (grids).
- If learners follow volume at all, dummy dimensions are a free, data-independent Occam regulariser.

**Prediction.** The minimal-width hit rate rises with u, and the gain comes from fewer surplus units.

**Status.** **Not supported** (Spike 308, P490). Over u = 0, 2, 4, 6 the minimal-width rate stays flat (59.4%, 58.8%, 57.6%, 62.4%) and overshoot does not fall.

**L1′ (what the failure points to).** Gradient descent is *blind* to the irrelevance razor. The volume measure's preference for the minimal circuit grows like u! per surplus used unit, while GD's does not move. Prediction: an exact or approximate Bayesian sampler (for example, importance-sampled posteriors on the same tasks) shows a minimal-width rate rising toward 1 with u, while GD stays flat. The gap between them is a quantitative, u-indexed measure of how far SGD is from a Bayesian sampler.

---

## L2. Three universality classes of Occam's razor, set by the parameter type

**Conjecture.** The functional form of the razor depends only on how an irrelevant input can enter a program, not on the model.

| class | how an inert input enters | volume law in u | proved instance |
|---|---|---|---|
| **polynomial** | through a bounded number of syntactic slots (leaves) | deg_u N = s − 1 − complexity | ∧/∨, ∧/⊕ formulas (Theorems 1, 2, 10) |
| **exponential** | one finite-alphabet parameter per (unit, input) | (alphabet)^{u·(free units)} | threshold grids (Theorem 6) |
| **factorial** | one continuous parameter per (unit, input) | (u!)^{−needed units} | real-weight threshold (Theorem 7); ReLU (Theorem 8) |

**The sharp new prediction: precision crossover.**
- A weight grid of resolution δ sits *between* the classes. A needed unit's inert weights must lie in an ℓ₁-ball of radius r; on the grid that ball contains Σ_k 2^k C(u, k) C(r/δ, k) points.
- That count is factorial-like, (2r/δ)^u/u!, for u ≪ r/δ, and polynomial, about (2u)^{r/δ}/(r/δ)!, for u ≫ r/δ.
- So **a quantised network with b bits per weight switches from a factorial to an exponential razor at u* ≈ r·2^b.** Weight precision decides which Occam class a network lives in, and below u* a quantised network is as Occam-biased as a continuous one.

**Why it would matter.** It is a classification of Occam razors in the spirit of Erlangen: three classes, determined by one structural datum. It would also predict when quantisation changes inductive bias.

**Test.** Count networks on finer grids (W = 1…8, rescaled weights) at m = 2 and locate the crossover u* ∝ W.

**Status (27 Dec).** Two tests held.
- *Spike 309 (P491), HELD ×3:* the same real-weight networks switch class when only the prior changes. With an atom at zero (spike-and-slab, q = ½), the slope of D on ln u is −0.05 (AND) and −0.15 (XOR), against −0.94 and −2.08 under the uniform prior. D sits near log ½ per needed unit.
- *Spike 312 (P494), HELD ×2:* inert headroom grows with resolution (XOR ratios 1 < 1.96 < 3.45 at u = 1) and declines in u at W = 3.
- *Now a theorem (Theorem 12, P495; Spike 314 HELD ×4, six exact predictions):* N_u(XOR, W) = 16·S_W(u)², with S_W a slack-budget polynomial of degree W − 1. Original post-hoc observation: XOR counts are perfect squares, √N_u = 4, 20 + 8u, 8(u² + 5u + 7) at W = 1, 2, 3. The per-unit headroom is a polynomial of degree W − 1 in u, so the grid razor for a needed unit is polynomial with degree equal to the weight budget, and the factorial law is its continuum limit.

---

## L3. The inert spectrum: a complexity invariant finer than any size measure

**Conjecture.** The full sequence N₀(f), N₁(f), N₂(f), … (the *inert spectrum*) refines every size-based complexity measure. Its corrections beyond the leading rate detect arithmetic structure in f (parity gaps, lattice slices) that circuit size cannot see.

**Evidence already in hand.** At m = 4, all 39,552 tasks needing three unit-weight neurons have the same w* = 3, yet 160 of them have N₁/N₀ = 1.25 or 1.26 while the rest have exactly 1 (Spike 302). Their spectra separate them, and the separation has a mechanism: a parity gap in a neuron's pivotal region.

**Prediction.** Tasks with equal minimal width but different spectra differ in learnability: absorbing tasks give gradient descent extra flat directions.

**Test.** Compare the minimal-width hit rates and convergence speeds of absorbing and non-absorbing tasks with equal w*.

**Status (27 Dec), Spike 311 (P493).**
- *Partly refuted.* Every slice-with-gap task absorbs (96/96, H311.2 HELD), but these are not all the absorbers: 64 of 160 lie outside (H311.1 BROKEN).
- *Post hoc:* the 64 are exactly the threshold functions needing a weight of 2, which unit-weight networks emulate with three neurons.
- So the inert spectrum sees two arithmetic mechanisms that w* cannot distinguish: a parity gap on a slice, and weight emulation.
- *Learnability (Spike 319, P500):* GD keeps about 2× more inert weight on absorbing tasks (p = 5 × 10⁻¹²). For the weight-2 class this is a live-width confound; part of the effect survives for the parity-gap class (1.70× and 1.20× at equal live width). Weak support.
- *Mechanism (Spikes 325, 328; P506, P509):* not unit margins (refuted) but **cross-unit cancellation**. Inert weights of (mostly two) units cancel in the output, the smooth analogue of multi-unit slack directions.
- *Held out (Spike 313, P497):* at u = 2 the same 160 tasks, and no others, absorb, with one count per class. **L6's gauge capacity depends on the mechanism:** the parity gap has capacity exactly 1 (N_u = 384 + 96u, linear), while weight emulation grows quadratically (second difference 192).

---

## L4. Mechanism phase transitions in program space

**Conjecture.** As u grows, the mechanism that dominates the uniform measure changes at sharp thresholds. Below u*(f) ≈ (margin radius of the minimal mechanism), redundant, large-margin mechanisms carry most of the volume; above it, the minimal mechanism wins super-exponentially.

**Evidence.** In the ReLU tests (Spikes 305, 307), the log-probability increments are flat where the theory predicts curvature. That is the signature of the redundant phase if u < u*. In the threshold tests, where the margin radius is ≲ 2, the minimal phase is reached by u ≈ 9 (Spikes 300–301).

**Prediction.** The fraction of sampled computing networks that are minimal shows an S-shaped jump near u*. Learners trained below u* use redundant mechanisms, and above it minimal ones; this ties L1 to L2.

**Status (27 Dec): HELD for the volume measure (Spike 310, P492).** The minimal-mechanism share of AND networks under the uniform measure is 0.870, 0.927, 0.957, 0.972, 0.995, 0.998, 0.999 at u = 0…6. The non-minimal share falls about 3× per input, steepest between u = 3 and 4. Gradient descent moves +0.03 over the same range (P490), so the second half of the prediction ("learners follow") fails for SGD. That is L1′.

---

## L5. The volume razor is harsher than description length

**Conjecture.** The uniform weight prior charges each needed unit about u·log u nats (Theorem 7). A description-length (MDL) prior charges about m·log u: one has to name which m of the m + u inputs a unit reads. So **the volume razor is super-MDL by a factor of about u/m**.

**Why it would matter.**
- Volume-based (Bayesian, random-initialisation) Occam and MDL Occam are often treated as the same thing. Here they provably differ in order of growth.
- Consequence: Bayesian posteriors over continuous-weight networks concentrate on minimal-width circuits far faster than MDL predicts as irrelevant features grow, and sparse priors (Laplace, spike-and-slab) should restore MDL scaling.

**Test.** Compare posterior mass on minimal and non-minimal mechanisms under uniform and Laplace priors as u grows (importance sampling as in Spike 301).

**Status (27 Dec): HELD for spike-and-slab (Spike 309, P491), with a proof sketch (Proposition 13: D → w*·log q, approached from above as u^{−1/2}).** An atom at zero restores MDL-type scaling: about log 2 per needed unit per irrelevant input, against u·log u under the uniform prior. L5 merges into L2: what matters is whether the prior has an atom (a discrete "off" state), not the model. **Decided (Spike 318, P501):** estimated on the same draws as the uniform prior, a Laplace prior gains a constant 0.80 nats per needed unit per input (95% of the log density ratio) with no growth in u. A density rescales the factorial razor; only an atom changes its form.

---

## L6. Gauge capacity: networks can hide information in parity gaps

**Conjecture.** The parity-gap mechanism (Spike 302) is a family of *function-preserving* weight directions, i.e. a gauge freedom of the parameter-to-function map. Its size grows with width and input dimension. Wide networks can then carry weight-encoded information that is invisible on every input: steganographic capacity tied to the arithmetic of the task.

**Prediction.** The maximal inert support carried by a needed neuron grows with width at fixed m (0 at width 2 by Theorem 3, > 0 at width 3 by Spike 302), with a formula in terms of lattice slices of the task's minimal circuits.

**Test.** For each width-3 absorbing task, compute the maximal inert support over minimal networks, and extend to width 4.

**Status (28 Dec): HELD as an exact law (Spikes 313, 317; Proposition 14, P499).** Gauge capacity is an integer per mechanism, and it equals the degree of the task's count in u:
- parity gap: capacity 1, N_u = 384 + 96u;
- weight emulation: capacity 2, N_u = 7,488 + 1,968u + 192·C(u, 2);
- non-absorbing tasks: capacity 0.

All 160 absorbers were predicted at u = 3 before counting.

A second channel, *compensation by masked flips*, appears in 2-unit networks at m = 3 (Spike 316, P498): one unit flips a row the partner already masks. It depends on resolution; for f = 25 it opens only at W = 3, adding exactly 176 networks per inert input.

---

## Order of attack

1. L1 now: it is cheap, decisive, and would be the most surprising.
2. L2's crossover next: a precise number, u* ∝ resolution, from counters we already have.
3. L3 and L4 from existing data plus one sampler run each.
4. L5 and L6 after that.

---

## Synthesis (28 Dec): the slack-region picture

The tested leaps converge on one object. For a network configuration c that computes f, the **slack region** A(c) is the set of threshold shifts under which c still computes f. Irrelevant inputs enter only as shifts, so (Theorem 15, P503):

  N_u(f) = Σ_c #{inert vectors whose subset sums all stay inside A(c)}.

Each leap is a property of these regions:
- **L2, the razor's class.** Bounded regions on a grid give a polynomial razor whose degree is the capacity. A region containing a line (a free unit) gives an exponential razor (Theorem 6). Continuous weights with a density give a factorial razor through zonotope volumes (Theorem 7); a peaked density only rescales it (P501, P502). An atom at zero makes it exponential (P491, Proposition 13).
- **L3 / L6, the inert spectrum and gauge capacity.** Capacity κ is the largest number of non-zero inert vectors that fit in a region, and it equals the degree of N_u (Proposition 14, P499). Box regions give Theorem 12's product formula. Non-box regions are compensation by masked flips (P498).
- **L4, phase transitions.** Under the uniform measure, regions with more needed units pay factorially more, so the minimal mechanism takes over quickly as u grows (P492).

The slack-region algorithm computes N_u in time independent of 2^u. It predicted 28 unseen counts exactly (Spike 321).
