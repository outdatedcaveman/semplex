# Spike 293: does gradient descent find what counting predicts? Live width and inert weights of trained networks (A9; learning-side test of the network codimension law)

**Date:** 2026-12-27 · **Status:** pre-registered (this commit, before any run) · **Programme:** `research/NETWORK_CODIMENSION.md` (P465–P468), gap A9 ("what the hidden layer represents: how many hyperplanes the layer effectively uses and whether that number falls toward the minimum"). This is also the basin switch after Spikes 290–292 (AGENTS.md rule 6): from counting to training.

## Question

The network codimension law describes the *counting* measure:
- a uniform prior over networks with u inert inputs puts weight ∝ (2W+1)^{−u·w*(f)} on f;
- neurons a task does not need are free, while needed neurons absorb no inert weights (Theorem 3).

Does *training* end in the corresponding place? This spike measures two things:
1. **Live width.** How many hidden units a trained network actually uses, compared with the task's minimal width w*(f).
2. **Inert weights.** Whether live units carry small inert weights relative to their relevant ones.

## Setup

- **Tasks.** One representative per n = 4 atlas NPN class of exact cost 1, 3 and 4: 15, 128 and 78 classes. Their minimal widths w* are 1, 2 and 3 (atlas shapes (1,), (2,1), (3,1)).
- **Data.** Inputs are 4 relevant bits plus u = 4 inert bits. The training set is all 256 rows, labelled f(x).
- **Network and training.**
  - MLP 8 → 8 → 1 with tanh hidden units and ±1 coding.
  - Full-batch GD on MSE, as in Spike 281: init N(0, 0.05²), zero biases, lr 0.05, 30,000 steps.
  - Seeds 0, 1, 2: 663 runs.
- **Converged run.** sign(output) equals the target on all 256 rows.
- **Live unit.** A unit is live if replacing its activation by its mean over the 256 rows changes the sign of the output on at least one row. The live width is the number of live units.
- **Inert ratio.** For a live unit, ‖w_inert‖₂ / ‖w_relevant‖₂ over its incoming weights.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H293.1 | Training finds minimal width: live width = w*(f) | In ≥ 60% of converged runs | In ≤ 25% of converged runs |
| H293.2 | Live width orders like complexity | Mean live width strictly increases over w* = 1, 2, 3 | Not monotone |
| H293.3 | Live units ignore inert inputs, the learning analogue of Theorem 3 | Median inert ratio over live units ≤ 0.10 | Median ≥ 0.30 |

Between the bounds is NEITHER.
- Also reported: the distribution of live width minus w*, the convergence rate, and the inert ratio of non-live units.
- Interpretation caveat, stated in advance: at small initialisation, inert weights may stay small simply because their gradients average out over the full inert cube. H293.3 is reported together with the non-live units' ratio, so implicit bias can be told apart from mere non-growth.

**What a verdict means.**
- **H293.1 holds:** gradient descent finds the counting measure's Occam choice, a minimal-width solution. That would be a dynamical result for A9 and E2.
- **H293.1 breaks:** trained networks spread the task over more units than needed. The counting Occam prior on width is then not what training implements, even though it orders tasks (H293.2).

## Results

(to be filled after the run)
