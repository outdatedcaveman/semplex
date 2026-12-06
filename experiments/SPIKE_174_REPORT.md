# Spike 174: Testing the graded Nerode lower bound on trained GRUs

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 167–169 (P294, P297, P298: gated learners place states by shortest-separation Nerode depth k). **New theorem (proved in Lean before this spike):** `nerode_depth_lower_bound` in `proofs/lean-mathlib/NerodeDepthBound.lean`. If each letter's update is Λ-Lipschitz, the readout is L-Lipschitz, and outputs are read by sign with margin m, then two states first separated at depth k satisfy dist ≥ 2m / (L Λᵏ). **Gaps:** A12; the unification line.

## Why this test

The theorem explains the *shape* of the graded geometry: the minimum distance between two states shrinks like Λ^(−k) with their Nerode depth. Its constants are measurable in a trained GRU:
- the readout norm L;
- the margin m;
- the effective expansion Λ of a one-letter update on visited hidden states.

The test has three parts:
1. the bound holds empirically (a check on the constants: the theorem cannot fail if they are right);
2. learners sit *near* the bound, as a minimal-norm tendency (P282) would suggest;
3. the measured decay of distance with k follows Λ across automata.

## Design

- **Learners.** Spike 113's saved GRUs (`gru_a`) for Spike 87's 16 automata; Spike 168's probe sequences (seed 16,800 + id).
- **Constants, per automaton:**
  - L = ‖W_readout‖₂ (spectral norm of the linear readout);
  - m = the 5th percentile of |readout logit| over visited positions;
  - Λ = the 95th percentile, over 2,000 random pairs of visited hidden states and all letters, of dist(F_x(a), F_x(b)) / dist(a, b), where F_x is one GRU step with letter x.
- **Pairs.** 5,000 random pairs of visited positions in different states with finite Nerode depth k. Bound B = 2m / (L Λᵏ).
- **Measures, per automaton:**
  - `valid`: the share of pairs with dist ≥ B;
  - `tight`: the median of dist / B;
  - decay base b: the slope of log(mean distance) on k across k levels (for automata with ≥ 2 levels), b = exp(−slope).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H174.1 | The bound holds with empirical constants | median `valid` ≥ 0.95 | ≤ 0.80 |
| H174.2 | Learners sit near the bound | median `tight` ≤ 3 | ≥ 10 |
| H174.3 | The measured decay with depth follows the learner's expansion | Spearman across automata between log b and log Λ ≥ 0.5 | ≤ 0 |

Anything else is *neither*.

**Pre-stated reading.**
- **All held:** the graded Myhill–Nerode geometry is explained. Learners place states as close as the Lipschitz–margin bound allows, so distance decays with Nerode depth at the rate the learner's own dynamics expands.
- **H174.2 broken:** the bound is valid but slack, and the ordering must come from elsewhere.

## Commands

```
python -m experiments.spike174 run
python -m experiments.spike174 analyse
```

## Results

(to be filled after the run)
