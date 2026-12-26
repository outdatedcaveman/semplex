# Spike 270: AGOP concept energy as a leading indicator of alignment (follows Spikes 264, 265)

**Date:** 2026-12-19 · **Status:** pre-registered (this commit, before any training) · **Follows:**
- Spike 265 (P405): prospective alignment held at n = 4, interaction 0.43.
- Spike 264 (P392): the per-task alignment principle.
- Literature: Wang, Mallinar, Belkin & Warstadt (arXiv 2611.18933). "Concept Energy", the alignment between a concept subspace and the AGOP (average gradient outer product), peaks at or before probe decodability rises (LITERATURE_REVIEW, 2026-12-16 batch). The AGOP is the feature-learning operator of Radhakrishnan et al.

**Question:** is the learner's input-gradient geometry, measured early in training, a leading indicator of which completion it will choose, and so of alignment?

## Quantities

**AGOP of a net g on the 4-cube:** A(g) = (1/16) Σ_x ∇ₓg(x) ∇ₓg(x)ᵀ (4 × 4).
- **MLP:** the centred output g − g₀ in ±1 input units, so the analytic gradient of g minus that of g₀.
- **Transformer:** the input relaxed to x_t ∈ [0, 1], with embedding (1 − x_t)·e₀ + x_t·e₁. At bits this is exactly Spike 265's lookup. The gradient is ×2, to match ±1 units.

**Truth concept matrix:** G_f = (1/16) Σ_x D f(x) D f(x)ᵀ, where D_i f(x) = f(x | bit i = 1) − f(x | bit i = 0). This is the Boolean AGOP of f, and its diagonal is the influence vector.

**Concept energy:** CE(f, A) = ⟨A, G_f⟩_F / (‖A‖_F ‖G_f‖_F).

**CE advantage of the truth:** CE(f, A) minus the mean CE over the other 15 completions of the seen cells. This isolates the held-cell information.

## Design

- **Tasks:** Spike 265's frozen 92 tasks (42 LOCAL, 50 CIRCUIT; 12 seen and 4 held cells).
- **Learners:** Spike 265's recipes reimplemented with checkpoints, with new seeds.
  - MLP: 10 seeds (numpy 27_001), width 32, tanh, centred, GD 0.3, 4,000 steps.
  - Transformer: 5 seeds (torch 27_002), d 32, 2 layers, Adam 3·10⁻³, 1,500 steps.
- **Checkpoints:** 5%, 10%, 25%, 50% and 100% of training. At each one, record the AGOP, whether the run fits, and its held-cell accuracy.
- **Early** = the 10% checkpoint. **Final accuracy** = held-cell accuracy at 100%, over fitted runs. Each is averaged over the seeds of each task.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H270.1 | Early concept energy predicts generalisation | In both learners, Spearman ρ(early CE advantage, final held accuracy) over the 92 tasks ≥ 0.30 | ≤ 0 in either learner |
| H270.2 | The AGOP carries the alignment | ρ(early ΔCE advantage (TF − MLP), final Δaccuracy (TF − MLP)) ≥ 0.30 | ≤ 0 |
| H270.3 | Concept energy leads the outputs | In both learners, ρ(early CE advantage, final acc) > ρ(early held accuracy, final acc) | In both learners it is lower |

Anything between the bounds is NEITHER.

**Guard:** if either learner fits fewer than 80% of runs at the end, all verdicts are NO VERDICT.

**Reported, without verdicts:** the CE advantage trajectory over the checkpoints, and the family means (LOCAL vs CIRCUIT) of the early CE advantage.

**Checks before the run:**
- The concept matrix of a dictator is e₀e₀ᵀ, and that of 4-bit parity is the identity.
- The MLP's analytic input gradient matches finite differences to within 3·10⁻¹⁰.

## Results (2026-12-19)

Every run of both learners fitted (fit 1.0 / 1.0).

| | MLP | Transformer |
|---|---|---|
| ρ(early CE advantage, final held acc) | 0.441 | **−0.093** |
| ρ(early held acc, final held acc) | 0.838 | 0.972 |
| CE advantage at 5% → 100% | 0.054 → 0.049 | −0.005 → −0.004 |
| Early CE advantage, LOCAL / CIRCUIT | 0.069 / 0.038 | −0.010 / −0.007 |

ρ(early ΔCE, final Δacc) = −0.086.

- **H270.1 BROKEN:** the MLP passes (0.44), but the transformer's ρ is ≤ 0.
- **H270.2 BROKEN:** ρ = −0.086 ≤ 0.
- **H270.3 BROKEN:** in both learners, the early held-cell outputs predict the final completion better than the concept energy does (0.84 vs 0.44; 0.97 vs −0.09).

**Reading:**
- **The completion is chosen early.** At 10% of training, the held-cell outputs already rank-predict the final ones at ρ 0.84–0.97. There is no window in which the AGOP leads the outputs.
- **For the MLP,** the input-gradient geometry carries some truth information (ρ 0.44). But its CE advantage is *higher* on LOCAL tasks, where the MLP generalises worse, so it does not carry the alignment.
- **For the transformer,** the AGOP of the relaxed-embedding input carries no completion information (CE advantage ≈ 0 throughout). Interpolating between token embeddings may be off the learner's manifold. If so, the input-gradient AGOP is not the transformer's feature operator at this scale.

Wang et al.'s leading-indicator effect (concept energy peaking before decodability) is not reproduced on the 4-cube.
