# Spike 257: Sharpness as the transformer's representation cost (the scale-invariant counterpart of the path norm)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- P365 and P373: the transformer's weight norm and training-path costs are uninformative.
- `research/TRANSFORMER_BASIS.md`, prediction 3, after Hahn & Rofin 2024: sensitive functions sit at sharp, isolated minima.

**Cost.** For each candidate completion g, a transformer is trained to compute g on all 16 inputs; this is Spike 241's setting (shared init per task, no weight decay, Adam 3·10⁻³, 2,000 steps). Then:

  sharp(g) = mean over 16 draws of the fraction of the 16 output signs that flip when every parameter tensor is perturbed by ρ · rms(tensor) · N(0, 1), with ρ = 0.1.

This is scale-free, so layer norm's rescaling leaves it unchanged. Unfitted candidates get 1.5 × the task's maximum. The width-32 MLP is measured the same way, as a reference.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H257.1 | Sharpness explains transformer completions | ll(sharp_TF) ≥ ll(L_TV) | ll(sharp_TF) ≤ ll(L_0) + 0.30 |
| H257.2 | Sharpness tracks sensitivity (Hahn & Rofin) | Spearman ρ(sharp_TF, TV) over all 1,600 candidates ≥ 0.50 | < 0.20 |

Anything between the bounds is NEITHER.

**Reported, without a verdict:** ρ(sharp_MLP, PN), and the MLP sharpness law on MLP completions.
