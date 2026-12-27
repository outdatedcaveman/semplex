# Spike 299: Theorem 9 and the sharp gadget law against the exhaustive ∧/⊕ counts (theory-first; follows Spikes 286 and 288)

**Date:** 2026-12-27 · **Status:** pre-registered (no analysis yet) · **Follows:** P462, P463; Theorem 9 in `research/CODIMENSION_THEOREM.md`.

## Question

Theorem 9 (paper proof) bounds the number of distinct inert variables in an ∧/⊕ formula of size s computing f by s − μ(f), where μ(f) = min_k (L_k(f) + k) and L_k is the least relevant-leaf count with at most k NOT gates. The sharp gadget law conjectures the exact value:

  deg(s, f) = max over k with s ≥ L_k + 2k of [k + max(0, s − L_k − 2k − 1)].

Both are checked against the frozen exhaustive data. Neither statement has been compared with that data before this registration.

## Setup

- **Data.** Frozen u-degrees deg_u N_s(f) from `experiments/results/spike286.json:rows` (∧/⊕, m = 2, s ≤ 7) and `experiments/results/spike288.json:rows` (∧/⊕, m = 3, s ≤ 7). All non-constant f with a non-zero count are used.
- **L_k.** A new dynamic programme over all functions of m variables. Leaves are literals, gates are ∧ and ⊕, and NOT gates are counted with a budget k ≤ 4. L_0 must equal the frozen L_⊕ (sanity check).
- **Script.** `python -m experiments.spike299 analyse` → `experiments/results/spike299.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H299.1 | Theorem 9: deg ≤ s − μ(f) | no (s, f) violates it | any violation (the proof is wrong) |
| H299.2 | The sharp gadget law gives deg exactly | every (s, f) matches | ≥ 5% of (s, f) pairs mismatch |

H299.2 with between 0 and 5% mismatching is NEITHER. Also reported: how often Theorem 9's bound is attained, and every mismatch.

**What a verdict means.**
- H299.1 broken: the paper proof has an error.
- H299.2 held: the sharp law is exact on all available data, and only its "+1" step remains to be proved.
- H299.2 broken: inert variables can be absorbed in ways the gadget-plus-padding model misses.

## Results

(none yet)
