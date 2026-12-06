# Spike 168: Which semantic distance does the learned geometry follow? Shortest separation vs probabilistic divergence

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 167 (P294: GRU hidden-state distance follows the graded Nerode distance 2^(−k), median ρ 0.81, 16/16 automata). **Gaps:** A12; the syntax–semantics unification line.

## Why this test

P294 graded semantic distance by k, the length of the *shortest* continuation that separates two states. A learner trained on random sequences never sees "the shortest" separating word specifically. It sees how *often*, and how *soon*, random continuations separate two states. The natural candidate for a law of learned geometry is therefore a **probabilistic Nerode distance**:

  D_H(q, q′) = Σ_{h=0}^{H} Pr_w[O(δ(q, w₁…w_h)) ≠ O(δ(q′, w₁…w_h))],

the expected number of output disagreements over the next H letters of a uniformly random continuation. (The h = 0 term compares the current outputs.)

This is the semantic divergence the training signal actually measures. If the learned metric is the graded Myhill–Nerode structure of P294, its precise form should be D_H rather than 2^(−k). The test also asks whether learned distance decays monotonically with separation depth k.

## Design

- **Learners and data.** Spike 113's saved GRUs (`gru_a`) for Spike 87's 16 automata, with Spike 167's sequence protocol: 300 sequences of length 30, positions 5–29, seed 16,800 + id.
- **Distances between states** (pairs of distinct visited states):
  - centroid hidden distance;
  - 2^(−k);
  - 1/(1 + k);
  - D₁₀, computed exactly by propagating the pair-state distribution under uniform letters (including the stay letter).
  - Equivalent states have k = ∞; for them 2^(−k) = 0 and 1/(1 + k) = 0.
- **Measures, per automaton with ≥ 4 visited states:**
  - Spearman ρ of centroid distance with each candidate;
  - monotonicity: whether the mean centroid distance decreases strictly across the distinct finite k levels present (automata with ≥ 2 levels).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H168.1 | The learned metric is the probabilistic Nerode distance | ρ(D₁₀) > ρ(2^(−k)) in ≥ 10 of the eligible automata (≥ 2/3 of them) | in ≤ 1/3 of them |
| H168.2 | Learned distance decays monotonically with separation depth | strict decrease in ≥ 80% of automata with ≥ 2 levels | ≤ 50% |
| H168.3 | D₁₀ is a near-exact ordinal law of the geometry | median ρ(D₁₀) ≥ 0.85 | ≤ 0.6 |

Anything else is *neither*.

**Pre-stated reading.**
- **H168.1 and H168.3 held:** the learned geometry is the probabilistic Nerode metric. A learner's state code embeds how often, and how soon, continuations tell meanings apart. That is a graded, statistical Myhill–Nerode theorem for learners, and the target for a proof.
- **H168.1 broken:** shortest separation, a worst-case notion, organises the geometry better than average divergence.

## Commands

```
python -m experiments.spike168 run
python -m experiments.spike168 analyse
```

## Results

(to be filled after the run)
