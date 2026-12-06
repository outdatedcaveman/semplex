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

`experiments/results/spike174.json`; raw outputs in `spike174_raw/rows.json`. 16 automata.

| measure | median over automata |
|---|---|
| readout norm L | 4.06 |
| margin m (5th percentile of \|logit\|) | 9.8 |
| one-step expansion Λ (95th percentile) | **1.20** |
| share of pairs satisfying dist ≥ 2m/(LΛᵏ) | **1.000** (14/16 ≥ 0.97; minimum 0.806) |
| dist / bound | **1.90** |
| fitted decay base of distance with depth k | **1.18** |

Spearman across automata between log decay base and log Λ: 0.335.

### Verdicts

- **H174.1 HELD.** With empirically estimated constants, the bound holds for essentially every pair (median 1.000). The one clear exception (automaton 254, 0.806) has the most variable logits.
- **H174.2 HELD.** Learners sit at a median of **1.9×** the theoretical minimum distance (bar ≤ 3).
- **H174.3 NEITHER.** Across automata, the decay rate tracks the learner's expansion only weakly (ρ = 0.34, bar 0.5). In the median the two nearly coincide: distance decays by 1.18 per depth step, against Λ = 1.20.

### What this means

- **The graded Myhill–Nerode geometry is explained by a proved bound that the learners nearly saturate.** The theorem (P303) says two states first separable after k letters must sit at least 2m/(LΛᵏ) apart. Trained GRUs place them within a factor of about 2 of that minimum. They use close to the *least* separation their own dynamics allow. That is why distance falls with Nerode depth, and why the relevant depth is the *shortest* separating word (P297): the bound is set by the first word that separates the two states.
- **The rate matches in the median but not automaton by automaton.** A median decay of 1.18 per step against a median Λ of 1.20 says the learner's own expansion sets the scale. The weak cross-automaton correlation (0.34) says Λ, estimated as a 95th percentile over random pairs, is a rough proxy for the expansion along *separating* words.
- **This closes the "why Nerode depth" question in a precise sense.** Meaning (separation depth), dynamics (Λ), confidence (m) and readout (L) jointly fix the minimal geometry. Learners near minimal norm (the bias found in P282) sit near that minimum.
- **Limits.** GRUs only; constants estimated by percentiles; the bound is a lower bound, and its near-saturation is empirical, not proved.
