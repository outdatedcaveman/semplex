# Spike 271: holonomy of Plato's-key maps between MLPs and transformers (follows Spikes 108, 265)

**Date:** 2026-12-19 · **Status:** pre-registered (this commit, before any training) · **Follows:**
- Spike 108 (P232): Plato's key on the Boolean atlas. Orthogonal Procrustes maps between trained nets transport answers.
- Spike 265 (P405): MLPs and transformers complete differently, aligned with their energies.
- Literature: "Plato's Decomposition: using holonomy on Plato's Key" (pub.verisleta.cloud; LITERATURE_REVIEW, 2026-12-16 batch). Procrustes maps form a discrete connection on model space. Its holonomy around cycles separates shared, flat ("Platonic") directions from learner-specific, curved ones.

**Question:** is the connection flat within an architecture and curved across architectures, and does the curvature track where the architectures disagree on unseen inputs?

## Design

- **Tasks:** Spike 265's frozen 92 n = 4 tasks (12 seen and 4 held cells).
- **Learners:** Spike 265's recipes, 4 seeds each, new seeds.
  - MLP: numpy 27_101; the representation is the trained hidden layer h(x) ∈ ℝ³².
  - Transformer: torch 27_102; the representation is the pooled, normalised residual stream ∈ ℝ³².
  - Only fitted runs are used.
- **Embedding:** the top 8 principal coordinates of each model's 16 representations, centred and scaled to unit Frobenius norm.
- **Connection:** for each ordered pair of fitted models on a task, the orthogonal Procrustes map R_ab fitted on the 12 seen inputs only (centred).
- **Holonomy:** for each triple (a, b, c), H = R_ab R_bc R_ca, a map of a's space to itself.
  - Curvature κ = ‖H − I‖_F / √16.
  - κ = 0 for a flat triangle. For random orthogonal maps it is about 1 (the reference is reported).
  - Triples are **within** (all MLPs or all transformers) or **mixed**.
- **Disagreement:** per task, compare the MLP majority and the transformer majority on each held cell; a tie counts 0.5. The task's disagreement is the mean over its 4 held cells.
- **Excess curvature:** a task's mean mixed κ minus its mean within κ.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H271.1 | The connection is curved across architectures | mean κ(mixed) / mean κ(within) ≥ 1.2 | ≤ 1.0 |
| H271.2 | Curvature is where the completions part | Spearman ρ(excess curvature, MLP–transformer disagreement on held cells) over tasks ≥ 0.30 | ≤ 0 |

Anything between the bounds is NEITHER.

**Guard:** if either learner fits fewer than 80% of runs, both verdicts are NO VERDICT.

**Reported, without verdicts:**
- The random-map κ.
- The family means (LOCAL vs CIRCUIT) of within κ, mixed κ, excess curvature and disagreement.

**Checks before the run:**
- An isometric copy is mapped exactly (residual 0).
- Three isometric copies give κ = 9·10⁻¹⁶.

**Caveat:** the principal coordinates use all 16 representations, held inputs included. No labels enter, but the maps are fitted on seen inputs only.
