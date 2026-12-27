# Spike 290: complexity as an exponential codimension rate in threshold networks (the codimension law beyond formulas)

**Date:** 2026-12-27 · **Status:** pre-registered (this commit, before any count) · **Programme:** `research/COPY_FROBENIUS_PROGRAMME.md` (CF2), `research/CODIMENSION_THEOREM.md` (formula theorem P458), and the n ≤ 4 threshold atlas (`atlas/`).

## Question

For And/Or formulas, the number of size-s programs for f grows like u^{s−1−L(f)} in the number u of inert variables: a theorem (P458). This spike asks the same question for the model semplex is built on, layered threshold networks. The prediction is derived on paper before any count.

**Model.**
- m relevant inputs x and u inert inputs y.
- w = 2 hidden neurons h_i = [a_i·x + b_i·y ≥ t_i], with a_i ∈ {−1,0,1}^m, b_i ∈ {−1,0,1}^u, t_i ∈ {−(m+u), …, m+u+1}.
- Output o = [v₁h₁ + v₂h₂ ≥ t₀], with v ∈ {−1,0,1}², t₀ ∈ {−2, …, 3}.
- N_u(f) is the number of parameter tuples, neurons ordered, with o(x, y) = f(x) for all x, y.

**Prediction: an exponential codimension law.**
- Let w*(f) be the least number of hidden neurons that must be non-constant and relevant to the output: 0 for constants, 1 for non-constant threshold functions, 2 for the rest. This is the atlas's "min determining width".
- An irrelevant or constant neuron accepts any inert weights, giving 3^u choices. A relevant neuron can absorb only boundedly many nonzero inert weights.
- Hence N_u(f) = 3^{u·(w − w*(f))} · poly(u), i.e. **log₃ N_u(f) / u → w − w*(f)**.
- The lower bound is elementary: a minimal realisation plus w − w* neurons with v_i = 0 and arbitrary weights. The upper bound is the claim under test.

## Setup

- m = 2 with u = 0…5, all 16 functions; m = 3 with u = 0…4, all 256 functions.
- Exhaustive count in C (`experiments/c/spike290_thresh.c`): hidden-neuron truth tables with multiplicities, all ordered pairs, all output settings.
- w*(f) comes from the u = 0 counts: 0 if f is constant, 1 if some single-neuron-relevant realisation exists, i.e. f is a threshold function, else 2. Functions with N_u = 0 are not realisable and are excluded.

## Estimator and hypotheses

- Slope σ(f) = log₃(N_U(f) / N_{U−2}(f)) / 2, with U the largest u (5 for m = 2, 4 for m = 3). The predicted limit is 2 − w*(f).
- At finite u, polynomial factors add roughly d·log₃(U/(U−2))/2, about 0.1–0.4 for small d.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H290.1 | Exponential codimension law: σ(f) ≈ w − w*(f) | \|σ(f) − (2 − w*(f))\| ≤ 0.5 for every realisable f at both m | Some f has \|σ(f) − (2 − w*(f))\| > 1 |
| H290.2 | Occam prior on first-layer width: every w* = 1 function has more realisations than every w* = 2 function at u = U | True at both m | Some w* = 2 function has N_U ≥ some w* = 1 function |

Between the bounds is NEITHER.

**What a verdict means.**
- **H290.1 holds:** the codimension law extends from formulas, polynomial in the inert variables, to threshold networks, exponential in them. The exponent is the network's minimal width, the complexity measure of semplex's atlas. A uniform prior over networks with inert inputs is then an exact Occam prior on first-layer width.
- **H290.1 breaks:** relevant neurons can absorb inert inputs at an exponential rate after all, and the network analogue needs another invariant.

## Results

(to be filled after the run)
