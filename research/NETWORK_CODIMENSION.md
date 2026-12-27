# Complexity as an exponential codimension rate in threshold networks

**Date:** 2026-12-27 · **Status:** a lower bound and a key lemma proved on paper; the general upper bound is conjectured and supported exhaustively (Spike 290, P465). · **Programme:** the network analogue of `research/CODIMENSION_THEOREM.md` (P458, P461).

## Setting

- **Inputs.** m relevant inputs x ∈ {0,1}^m and u inert inputs y ∈ {0,1}^u.
- **Network.** A one-hidden-layer threshold network [w, 1]:
  - hidden neurons h_i = [a_i·x + b_i·y ≥ t_i], i = 1…w, with integer weights in [−W, W];
  - output o = [v·h ≥ t₀];
  - thresholds range over finite integer intervals large enough to realise every behaviour. Their sizes grow linearly in u, a polynomial factor only.
- **Count.** N_u(f) is the number of parameter tuples with o(x, y) = f(x) for all x, y.
- **Complexity.** w*(f) is the least number of hidden neurons that must be non-constant and relevant in a network of the model computing f: 0 for constants, 1 for single-neuron functions, and so on. This is the "min determining width" of semplex's atlas, restricted to the weight range.

## Statement

**Conjecture (exponential codimension law).** For every f realisable in the model,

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

## Evidence (Spike 290, P465)

| m | w* | slope log₃(N_U/N_{U−2})/2 | predicted limit |
|---|---|---|---|
| 2, 3 | 0 | 2.26 | 2 |
| 2, 3 | 1 | 1.116–1.121 | 1 |
| 2, 3 | 2 | **0.000**, i.e. counts constant in u (16 for XOR; 32 or 72 at m = 3) | 0 |

The excess over the limit at w* = 0 and 1 comes from the polynomial threshold factors. The ratios N_{u+1}/N_u fall steadily toward 3 (w* = 1) and 9 (w* = 0): 3.78, 3.62, 3.52, 3.45, 3.39 for an m = 2 threshold function.

## Reading

- **Formulas** (P458): the count is polynomial in u, with degree s − 1 − L(f). Complexity is the *degree* deficit.
- **Threshold networks** (this note): the count is exponential in u, with rate (w − w*(f)) log 3. Complexity is the *exponential-rate* deficit.

In both models, a uniform measure over programs with many inert inputs is an exact Occam prior on that model's complexity. For networks, every extra neuron a task needs costs a factor 3^{−u}. This gives an explicit counting mechanism for an Occam pull toward minimal width, the quantity semplex's atlas tabulates. It is a statement about counting measures, not about gradient training.
