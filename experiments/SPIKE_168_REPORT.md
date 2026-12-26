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

`experiments/results/spike168.json`; raw outputs in `spike168_raw/rows.json`. 15 automata with ≥ 4 visited states. The run finished before a worker restart, and the analysis was made afterwards from the saved raw file.

| candidate semantic distance | median Spearman with learned centroid distance |
|---|---|
| **2^(−k)** (shortest separation) | **0.767** |
| 1/(1 + k) | 0.767 |
| D₁₀ (expected disagreements over 10 random letters) | 0.457 |

- D₁₀ beats 2^(−k) in 1 of 15 automata.
- Strictly monotone decay over k levels in 9 of 15 (0.60).

### Verdicts

- **H168.1 BROKEN.** The probabilistic divergence D₁₀ beats shortest separation in only 1 of 15 automata.
- **H168.2 NEITHER.** Learned distance decreases strictly with separation depth in 60% of automata (held ≥ 80%, broken ≤ 50%).
- **H168.3 BROKEN.** The median ρ for D₁₀ is 0.457 (broken ≤ 0.6).

### What this means

- **The learned metric is worst-case semantic, not average semantic.** States are placed by *how soon some* continuation separates them, i.e. the classical Nerode depth. *How often* random continuations separate them, the statistic training samples, matters far less. That is a surprising and sharp form of the graded Myhill–Nerode result (P294). The geometry tracks the logical structure of distinguishability, not its statistics.
- 2^(−k) and 1/(1 + k) tie because only the *order* of k matters for Spearman. What learners encode is the ordinal depth of separation.
- **Monotonicity is common but not universal** (9/15). In the remaining automata a deeper level sometimes sits farther apart than a shallower one, so the grading is ordinal on average, not exact.
- **For a theorem:** the quantity to explain is the shortest-separation depth. A purely statistical argument (gradient magnitudes weighted by continuation frequency, i.e. the D_H picture I had proposed) predicts the wrong metric. The candidate mechanism must be one in which *any* separating continuation of length k forces a separation, as exact fitting of the next-symbol targets does.
