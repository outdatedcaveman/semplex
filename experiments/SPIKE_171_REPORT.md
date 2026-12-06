# Spike 171: Plato's Key without keys: unpaired alignment of learners by their semantic geometry, and its symmetry limit

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 167–169 (P294, P297, P298: gated learners' state geometry is the shortest-separation Nerode metric) and Spike 109 (P233: belief states transfer between GRUs by a rotation fitted on *paired* prefixes). **Gaps:** A12, A11; the unification line. **Source:** Syrota, Lopez I Serrano, Franck & Hauberg, arXiv 2611.11460 (NeurIPS 2026): two models of one data-generating process can be aligned *without pairs* through a shared metric, and the alignment is identifiable iff the data distribution breaks every symmetry.

## Why this test

If two independently trained learners both embed the *same semantic metric* (P294, P298), their state geometries are isometric up to noise. Then it should be possible to align them **without any paired data**, from the two distance matrices alone, by Gromov–Wasserstein matching.

Syrota et al. predict exactly when this must fail: when the data has a symmetry. For an automaton, the relevant symmetry is an **automorphism**, a permutation of states that preserves every transition and every output. Two states swapped by an automorphism mean exactly the same thing in all contexts, so no unpaired method can tell them apart.

A positive result would show that *meaning alone*, with no shared inputs, suffices to identify one learner's states in another's. That is a strong form of the unification thesis: the semantic geometry carries enough syntax to recover the correspondence.

## Design

- **Learners.** Spike 113's two independently trained GRUs per automaton (`gru_a`, `gru_b`; different seeds) for Spike 87's 16 automata.
- **Unpaired geometry.**
  - Each GRU is run on its *own* independent random sequences (300 × 30, seeds 17,100 + id and 17,150 + id; positions 5–29).
  - The visited-state centroid distance matrix D_a (resp. D_b) is computed over states visited by both.
  - True states are used **only to evaluate**, never to align. Centroids are labelled by true state, but the matching sees only the two distance matrices, with labels hidden.
- **Exact Gromov–Wasserstein.** Over all permutations π of the m common states, minimise Σᵢⱼ (D_a[i, j] − D_b[π(i), π(j)])². D_a and D_b are each scaled to unit Frobenius norm. With m ≤ 9 (the largest automaton has 9 states) this is exact enumeration.
  - Accuracy is the share of states with π(i) = i.
  - Chance is 1/m.
- **Symmetry.** The automorphism group of the output-labelled automaton: permutations σ of states with O(σq) = O(q) and σ(δ(q, x)) = δ(σq, x) for all letters x, computed by enumeration.
  - Automata with a nontrivial group are "symmetric".
  - The optimum is "ambiguous" if the second-best permutation's cost is within 5% of the best.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H171.1 | Semantic geometry alone identifies the learners' state correspondence (asymmetric automata) | median accuracy over asymmetric automata ≥ 0.90 | ≤ 0.50 |
| H171.2 | Far above chance overall | mean accuracy − mean chance ≥ +0.40 | ≤ +0.10 |
| H171.3 | Identifiability fails exactly with symmetry | the optimum is ambiguous in ≥ 80% of symmetric automata and in ≤ 20% of asymmetric ones | the ambiguity rates do not differ |

Anything else is *neither*. **Guard:** if no automaton is symmetric, H171.3 gets NO VERDICT.

**Pre-stated reading.**
- **H171.1–2 held:** learners can be aligned from meaning alone, a "Plato's Key without keys". The shared object between learners is the semantic metric itself, and the rotation of P233 is a consequence of it.
- **H171.3 held:** where meaning has symmetries, the correspondence is genuinely underdetermined, exactly as the identifiability theorem says. This connects to Theorem 15: circuits are determined only up to task symmetry.

## Commands

```
python -m experiments.spike171 run
python -m experiments.spike171 analyse
```

## Results

(to be filled after the run)
