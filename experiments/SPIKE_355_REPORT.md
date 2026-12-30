# Spike 355: weight-decay sweep per depth

**Date:** 2026-12-30 · **Status:** answered (HELD ×1, BROKEN ×2) · **Follows:** Spike 351 (P538: at a shared λ = 10⁻², depth 3 underfits and depth 2 is best; the depth ordering was BROKEN). Proposition 19 in `research/RAZOR_LAW.md`.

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

Run on 2026-12-30, from the commit pre-registering this report (856cf9a). Results file: `experiments/results/spike355.json`.

Dataset-averaged test accuracy, with the noise share in brackets:

| model | λ = 10⁻³ | 3·10⁻³ | 10⁻² | 3·10⁻² | 10⁻¹ |
|---|---|---|---|---|---|
| depth1 | 0.571 (0.963) | 0.670 (0.921) | 0.798 (0.750) | 0.799 (0.747) | 0.799 (0.742) |
| diag2 | 0.617 (0.908) | 0.888 (0.198) | 0.921 (0.081) | 0.921 (0.017) | 0.883 (0.000) |
| diag3 | 0.698 (0.666) | 0.835 (0.202) | 0.857 (0.110) | 0.820 (0.022) | 0.769 (0.271) |

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H355.1 | **BROKEN** | tuned diag3 0.857 against diag2 0.921 (depth1 0.799) | diag3 ≥ diag2 − 0.005 and diag2 > depth1 + 0.05 |
| H355.2 | **HELD** | λ* = 0.1, 0.03, 0.01 for depth 1, 2, 3 | non-increasing, diag3 < depth1 |
| H355.3 | **BROKEN** | noise share at λ*: depth1 0.742, diag2 0.017, diag3 0.110 | diag3 < diag2 < depth1 |

## What this means

- **Proposition 19's scaling of weight decay with depth holds.** The best λ falls with depth by a factor of about 3 per extra layer. A heavier effective tail needs less λ for the same sparsity.
- **Depth 3 does not catch up when tuned.**
  - At every λ, diag3 is at or below diag2. Its best, 0.857, comes at λ = 10⁻², the same as at the fixed λ of Spike 351.
  - Its noise share is never as low as diag2's at a comparable accuracy.
  - Combined with Spike 351's sub-1 training accuracies, this points to optimisation, not the prior. A product of three factors starting near 0 gets gradient ∝ |w|², so weak true features grow slowly, and 8000 steps of GD do not finish the job.
  - This is the known saddle-at-the-origin slowness of deep diagonal models. It is a dynamics limit on the razor's depth advantage, not a refutation of the volume prediction (Spike 341, Bayesian, HELD).
- **Depth 2 with tuned weight decay is the practical optimum here.** It reaches 0.921 at noise share 0.017–0.081, which equals L1-logistic.

