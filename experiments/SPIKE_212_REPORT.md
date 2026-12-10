# Spike 212: A mean-width certificate for automaton extraction, and the geometric price of a distinction

**Date:** 2026-12-10 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 180 (P307: Nerode refinement extracts the exact automaton from 27 of 32 GRUs), Spike 181 (P308: three-resolution stability certifies 24 and misses 3 exact models), P303 (deep-Nerode pairs lie within 2m/(LΛᵏ)). **Theory:** `research/EUCLIDEAN_SPECTRUM_NOTE.md` §3; `research/UNIFIED_THEORY.md` §4 item 4. **Gaps:** F1, U1.

## Why this test

The Crofton identity says that the share of random hyperplane cuts (threshold units) that split a set is proportional to the set's mean width. That gives a label-free, set-level size for each extracted meaning. Two uses follow:
- **Certificate.** Extraction should be exact when the meanings are well separated relative to their widths.
- **Theory.** The unified law prices distinctions in the learner's own geometry. Pairs of states that are distinguishable only by long words (deep Nerode pairs) should therefore be the *least* separated relative to their widths.

## Design

- **Models.** Spike 180's 32 GRUs (Spike 113 checkpoints), with the same hidden states: 400 sequences × 30 steps plus the initial point.
- **Extraction.** As in Spike 180: k-means K = 48, majority machine, then Moore minimisation to classes. Every hidden point gets the class of its fine cluster; points in unreachable clusters are dropped.
- **Mean width.** For each class c, W_c = √(2π)·E max_{h∈c}⟨g, h − mean⟩, with g ~ N(0, I) in the hidden space, using 2,000 draws (numpy seed 21_200). The Gaussian formula is intrinsic, so it equals the mean width in the class's own span.
- **Meaning index.** For a model, the index is min over class pairs of ‖μ_c − μ_c′‖ / (W_c + W_c′).
- **Labels.** "Exact" is Spike 180's `R_exact`. "Certified" is Spike 181's `stable`.
- **Crofton check.** 4,096 random affine threshold units, with direction uniform on the sphere and offset uniform on [−R, R], where R is the largest distance of any point from the overall mean. For each class, record the share of units whose sign varies within the class.
- **Depth.** For exactly extracted models, classes are matched to true Nerode classes through the product BFS. For each matched pair, take the separation ratio ‖μ_a − μ_b‖ / (W_a + W_b) and the Nerode depth (Spike 167 `nerode`).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H212.1 | The meaning index separates exact from inexact extractions | AUC ≥ 0.80 (27 exact vs 5 inexact) | AUC ≤ 0.60 |
| H212.2 | It adds to the stability certificate | with the threshold set at the largest index among inexact models (no new false positive by construction), ≥ 2 of the 3 exact-but-uncertified models lie above it | 0 of 3 do |
| H212.3 | Crofton sanity check | Spearman ρ(W_c, split share) ≥ 0.9, pooled over all classes | ρ < 0.7 (a measurement bug, not a theory failure) |
| H212.4 | Geometric price of a distinction: deeper Nerode pairs are less separated relative to width | Spearman ρ(depth, separation ratio) ≤ −0.30, pooled over the matched pairs of exact models | ρ ≥ 0 |

Anything between the two bounds is NEITHER.

## Commands

```
python -m experiments.spike212 run
python -m experiments.spike212 analyse
```
