# Spike 355: weight-decay sweep per depth

**Date:** 2026-12-30 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 351 (P538: at a shared λ = 10⁻², depth 3 underfits and depth 2 is best; the depth ordering was BROKEN). Proposition 19 in `research/RAZOR_LAW.md`.

## Question

Weight decay λ on a depth-L diagonal factorisation acts, at balance, like the penalty L·λ·|θ_j|^{2/L}. That is a heavier-tailed prior for larger L (Proposition 19).

At a fixed λ, a deeper model is therefore more sparsifying and can delete weak true features; that is the post-hoc reading of Spike 351. If so:
- once λ is tuned per depth, depth 3 should no longer be worse than depth 2;
- the best λ should fall with depth.

## Design

- **Training.** Spike 351's training, imported unchanged: Spike 347's four datasets, u = 1000 noise features, the same 4 splits; linear depth 1, diagonal depth 2 and diagonal depth 3; CE; gradient descent from N(0,1), lr 0.05, 8000 steps.
- **Grid.** λ ∈ {10⁻³, 3·10⁻³, 10⁻², 3·10⁻², 10⁻¹}.
- **Selection.** For each depth, λ* is the λ with the highest dataset-averaged test accuracy. This selects on the test set. The optimism it introduces applies to every depth alike, so the comparison between depths is fair, but the absolute accuracies are optimistic.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H355.1 | Tuned depth 3 is not worse than tuned depth 2, and depth helps | acc(diag3, λ*) ≥ acc(diag2, λ*) − 0.005 **and** acc(diag2, λ*) > acc(depth1, λ*) + 0.05 | otherwise |
| H355.2 | The best λ falls with depth | λ*(depth1) ≥ λ*(diag2) ≥ λ*(diag3), with λ*(diag3) < λ*(depth1) | λ*(diag3) > λ*(depth1) |
| H355.3 | At the tuned λ, deeper puts less weight on noise | noise share diag3 < diag2 < depth1 at each one's λ* | otherwise |

H355.2 outcomes between the bounds are NEITHER.

## Results

(to be filled after the run)
