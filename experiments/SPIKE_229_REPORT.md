# Spike 229: Does an inherited first-layer dictionary improve generalisation on real data? (F2a)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 213 (P343): picking among trained seeds cannot help, because seeds already sample the law. An F2 gain has to change what training samples.
- Spike 101: real-data tasks and the random-init nets used here.

**Theory:** `research/PATH_FORWARD_2026-12-11.md`, hypothesis F2a. The selection law samples completions by cost in the learner's own dictionary. Seeding that dictionary from a population of nets trained on a family of small threshold circuits changes the prior, the way an evolved developmental prior would. If real-world tasks resemble that family, held-out accuracy should rise. **Gaps:** F2, U1.

## Design

- **Source population.** The 150 synthetic n = 6 two-layer threshold functions of Spike 36 (`S36.tasks(6)`, one per function). Each is trained on all 64 inputs with Spike 36's recipe: tanh, width 8, Adam lr 0.03, output scale 0.5, 3,000 steps, 4 seeds, numpy seed 22_900. The pool is the first-layer units (w, b) of the fitted nets, up to 4,800 units.
- **Real tasks.** Spike 101's six datasets × 40 splits (cached `spike101_raw/tasks.json`), with 10 seeds each and the same recipe.
- **Three initialisations of the first layer.** Same seed streams; the output layer is always Spike 36's random init.
  - **R (random):** Spike 36's own init, a reimplementation that must reproduce `nets_<ds>.json`.
  - **I (inherited):** each of the 8 units drawn uniformly, with replacement, from the pool (numpy seed 22_901 + dataset index).
  - **M (norm-matched random):** Gaussian directions in (w, b), each rescaled to the norm of the pool unit I drew. This separates direction from scale.
- **Metric.** Held-out accuracy against the dataset's majority-vote truth f on the held cells, pooled over fitted nets and splits.

## Hypotheses and kill criteria

Δ is computed per dataset.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H229.1 | Inherited beats random | Δ(I − R) ≥ 0.01 in ≥ 4 of 6 datasets | Δ(I − R) ≤ 0 in ≥ 3 of 6 |
| H229.2 | The gain is in the directions, not the scale | Δ(I − M) ≥ 0.01 in ≥ 4 of 6 | Δ(I − M) ≤ 0 in ≥ 3 of 6 |
| H229.3 | Pooled effect | Mean Δ(I − R) over datasets ≥ 0.01, with a split-bootstrap 95% CI above 0 | CI entirely ≤ 0 |

Anything between the bounds is NEITHER.

**Guards** (a failed guard gives NO VERDICT):
- every arm must fit at least 90% of runs;
- R must reproduce at least 99% of the stored outputs of `nets_<ds>.json`.
