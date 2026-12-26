# Spike 180: Extracting the automaton a GRU computes, by Nerode refinement of its hidden states

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 174 and 176 (P303, P304: the graded Nerode lower bound, nearly saturated by GRUs; state pairs separated only by long words sit close together, at distances that shrink like Λ⁻ᵏ). **Front:** applications (mechanistic interpretability). **Gaps:** E3 applications line; A12.

## Why this test

**The application.** Mechanistic interpretability wants the algorithm a network computes, not only probes. For sequence models on regular languages, that algorithm is an automaton. The standard extraction quantises hidden states by geometric clustering, then reads transitions off the clusters (Omlin & Giles 1996; Weiss et al. 2018 use refinement inside L*). Clustering with k chosen geometrically, for example by silhouette, needs the clusters to be well separated.

**What P303/P304 predict.** States told apart only by long words are *necessarily* close: dist ≥ 2m/(LΛᵏ), and trained GRUs sit near that minimum. Geometry-only clustering should therefore merge exactly the deep-Nerode pairs. The remedy the theory suggests is to let *behaviour* rather than distance decide. Quantise finely, read each fine cell's output and transitions from the network itself, and minimise the resulting machine (Moore partition refinement). The extraction then needs no knowledge of the true automaton and no chosen k.

## Design

- **Models.** The 32 trained GRU-64s of Spike 113: Spike 87's 16 automata × 2 seeds (`gru_a`, `gru_b`).
- **Data.**
  - 400 random sequences of length 30 (seed 18,000 + id). Points are every hidden state after each letter, plus the initial state h₀ = 0.
  - Letter maps F_x(h) are computed by the GRU cell (one step from h).
  - Outputs are the sign of the network's own readout.
- **R (refinement extraction).**
  1. Fine k-means with K = 48 (seed 18,000 + id).
  2. Each cell gets the majority network output of its points, and for each letter x the majority cell of F_x(h).
  3. The start cell is the cell of h₀.
  4. Restrict to reachable cells, then Moore-minimise.
- **B (geometric baseline).** k-means with k ∈ {2,…,12} chosen by silhouette on a 3,000-point subsample. Outputs and transitions are read by the same majority rule; no minimisation.
- **O (oracle-k).** As B, with k = the true number of reachable Nerode classes.
- **Scores.**
  - *exact*: the extracted machine is output-equivalent to the true automaton on every nonempty word (product search from the two start states).
  - *acc60*: per-position output accuracy against the truth on 1,000 random strings of length 60 (twice the training length).
  - *size*: number of states.
- **Merges** (for H180.3). For each pair of distinct true Nerode classes (a, b), the pair is *merged by B* if the B-cluster holding most of a's points is also the one holding most of b's. Its depth is the length of the shortest separating word.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H180.1 | Nerode refinement recovers the exact automaton from the network alone | R exact in ≥ 26 of 32 models | ≤ 16 |
| H180.2 | Geometry-only clustering fails where refinement succeeds | B exact in ≤ (R exact − 8), and B under-counts states (k_B < n_true) in ≥ 16 models | B exact ≥ R exact |
| H180.3 | Which states geometry merges is predicted by Nerode depth (P303) | pooled over models, AUC of depth for predicting "merged by B" ≥ 0.70 | ≤ 0.55 |

Anything else is *neither*.

**Guards.**
- Models whose own accuracy is < 0.95 on fresh length-30 strings are reported but excluded from H180.1–2.
- H180.3 gives NO VERDICT if fewer than 20 merged pairs are pooled.

**Pre-stated reading.**
- **H180.1 and H180.2 held:** a theorem about representation geometry (P303) turns into an extraction rule that beats the standard geometric one. Depth-graded closeness is the specific reason the standard rule fails.
- **H180.3 held:** the failure is the predicted one, not generic clustering noise.
- **H180.1 broken:** the GRUs' behaviour is not finite-state at the resolution of K = 48 cells, or majority transitions are too noisy. Either way the theory gives no extraction advantage here.

## Commands

```
python -m experiments.spike180 run
python -m experiments.spike180 analyse
```

## Pre-verdict fix

The first launch crashed before producing any result: k-means received float64 points and float32 queries. All points are now cast to float32. The criteria are unchanged.
