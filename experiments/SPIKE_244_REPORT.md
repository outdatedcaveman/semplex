# Spike 244: Kernel costs for the transformer (its tangent kernel at init, and a Hamming smoother), with a seed-noise ceiling

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any analysis) · **Follows:** Spikes 230, 235 and 241 (P360, P365, P373). Three per-candidate fitting costs failed for transformers; multiscale total variation reaches −1.64 nats/run.

**Theory:**
- **The kernel-regime limit of the representation cost.** The minimum-norm interpolant in the network's tangent kernel at init has norm y_gᵀΘ⁻¹y_g. Layer norm cannot rescale it, because it is the cost of moving the function, not the weights.
- **An adaptive smoother's natural cost.** For a smoother, the kernel's own RKHS norm, here with a Hamming kernel exp(−d/ℓ) (after Anato et al. 2612.17155 and Nishikawa, JNNS 33:153).

**Gaps:** U1, F1.

## Design

- **Data.** A reanalysis of Spike 228's 500 transformer completions and Spike 139's MLP completions on the same 100 n = 4 tasks, with 16 candidates per task.
- **Θ_TF.** The empirical tangent kernel of Spike 228's transformer at init (16 × 16, gradients of the 16 outputs with respect to all parameters), averaged over 50 inits (torch seed 24_400).
- **Θ_MLP.** The same for the width-32 tanh MLP of Spike 235.
- **Cost.** C_K(g) = y_gᵀ(K + 10⁻⁶·tr(K)/16·I)⁻¹y_g, with y = ±1 labels.
- **Hamming-kernel cost.** K_ℓ(x, x′) = exp(−d_H(x, x′)/ℓ) with ℓ ∈ {0.25, 0.5, 1, 2, 4}. ℓ is chosen on each fitting fold by its log-likelihood and evaluated on the other fold.
- **Laws.** One parameter each, held-out ll per run (Spike 210 split).
- **Ceiling (exploratory reference, not a law).** A leave-one-seed-out predictor: each run is predicted from the task's other runs with add-½ smoothing over the 16 candidates. Its ll per run, set against the best cost law, says how much of the per-task structure any cost leaves unexplained.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H244.1 | The transformer's tangent-kernel cost explains its completions better than total variation | ll(C_ΘTF) − ll(L_MS) ≥ 0.10 | ll(C_ΘTF) ≤ ll(L_TV) |
| H244.2 | An adaptive Hamming smoother cost does | ll(C_Ham) − ll(L_MS) ≥ 0.10 | ll(C_Ham) ≤ ll(L_TV) |
| H244.3 | Most transformer selection is task-specific structure that no cost captures | ceiling − max(laws) ≥ 0.30 | < 0.10 |

Anything between the bounds is NEITHER.

**Reported, without a verdict:**
- C_ΘMLP on MLP completions, as a calibration;
- the same ceiling computed for the MLP.
