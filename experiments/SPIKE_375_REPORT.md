# Spike 375: does the trained margin imply the path-norm constant, at widths never tested?

**Date:** 2026-12-31 · **Status:** answered (gate missed: NEITHER ×3; HELD ×1) · **Follows:** Spikes 372–374 (P561–P564). **Gap:** U1.

P564 is post hoc: once an add-one smoothing step was removed, the initialisation prior conditioned on the trained margin implied β within 6 % of the measured value on fresh n = 4 tasks. The estimator was chosen after seeing that. Here it is fixed first and tested at widths 4, 16 and 32; every margin-prior result so far used width 8.

**Prior art (AGENTS rule 9).** Shared mind and library unreachable. Peleg \& Hein (arXiv:2407.03848; abstract and §1–3 read) report that SGD's normalised margin grows with width while random nets' does not. Their normalisation and setting differ from ours (normalised by path norm here). No novelty is claimed for conditioning on a margin.

> **Correction (2026-12-31, after the verdicts).** This note omits the closest work. Chiang et al. (ICLR 2023) already compared random and trained nets conditional on normalised loss, and Peleg & Hein (§4.1) dispute their conclusion. See `charter/LITERATURE_REVIEW.md` §5.

## Design

- **Tasks.** 200 fresh functions (100 of cost 3, 100 of cost 4), in neither Spike 139 nor Spike 369; 12 of 16 cells seen.
- **Nets.** Spike 139's recipe (Adam, wd 0.03, 3000 steps, init std 0.5) at widths 4, 16, 32; 40 seeds. m = per-task median normalised margin of fitted seeds 0–19 (at least 5 needed); scoring on seeds 20–39.
- **Prior.** Subset simulation at the same width, to margins 0, m/2 and m; two replicates of 2000 particles.
- **Estimator, fixed now.** Implied β: exp(−β·PN) fitted to the mean of the two replicates' **raw** sampler frequencies, no smoothing. Measured β: the same fit to the scored nets. PN is width-free (Spike 217's dictionary LP, class-averaged).
- **Gate.** At every width: m reached on ≥ 180 tasks and replicate TV ≤ 0.20. H375.4 does not use the sampler and is not gated.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H375.1 | The trained margin implies the measured constant | implied/measured β in [0.90, 1.10] at all three widths | outside [0.80, 1.25] at any |
| H375.2 | It is the trained margin that matters, not fitting alone | ratio at m/2 ≤ 0.85 at all three | ≥ 0.95 at any |
| H375.3 | Conditioning predicts better than the plain prior | gain ≥ 0.20 nats/run at all three | ≤ 0 at any |
| H375.4 | Trained margins grow with width | median over tasks of m(32)/m(4) ≥ 1.10 | ≤ 1.00 |

Outcomes between the bounds are NEITHER. Log-likelihoods still use add-one smoothing on 1000, because a run on a completion with zero counts would otherwise score −∞. The smoothed implied β is reported beside the raw one.

## Results

Run from the pre-registration commit (1f57fda). `experiments/results/spike375.json`. **Gate missed:** m was reached on 200/200 tasks at every width, but replicate TV is 0.219 at width 16 and 0.248 at width 32 (limit 0.20; 0.136 at width 4). H375.1–3 are therefore NEITHER.

| width | median margin | β measured | β implied (raw) | ratio (95 % CI) | ratio at m/2 | plain prior | margin prior | path norm, β = 3.2557 |
|---|---|---|---|---|---|---|---|---|
| 4 | 0.039 | 2.82 | 2.64 | 0.94 (0.88–0.99) | 0.74 | −1.536 | −1.287 | −1.204 |
| 16 | 0.061 | 3.57 | 3.95 | 1.11 (1.01–1.20) | 0.68 | −1.667 | −1.146 | −0.984 |
| 32 | 0.062 | 3.91 | 4.53 | 1.16 (1.04–1.29) | 0.66 | −1.712 | −1.189 | −0.908 |

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H375.1 | **NEITHER** (gate) | ratio 0.94, 1.11, 1.16 | held: all in [0.90, 1.10]; broken: any outside [0.80, 1.25] |
| H375.2 | **NEITHER** (gate) | largest ratio at m/2 0.74 | held ≤ 0.85; broken ≥ 0.95 |
| H375.3 | **NEITHER** (gate) | smallest gain +0.249 | held ≥ 0.20; broken ≤ 0 |
| H375.4 | **HELD** | 1.58 | ≥ 1.10 |

With the gate met, these numbers would have left H375.1 NEITHER and made H375.2 and H375.3 HELD.

## Post hoc (not verdicts; `research/checks/spike375_posthoc.py`)

- **The drift in the ratio is not replicate noise.** The two replicates give 0.94/0.93, 1.09/1.12 and 1.15/1.17. The ratio rises by 0.22 from width 4 to 32 (paired bootstrap over tasks, CI 0.11–0.35). A bias shared by both replicates is not excluded.
- **The path-norm "constant" depends on width.** Measured β rises by 1.10 (CI 0.84–1.40) from width 4 to 32. The frozen 3.2557 belongs to width 8.
- **The margin prior falls further behind as width grows:** 0.08, 0.16 and 0.28 nats/run worse than frozen path norm. Every interval excludes 0.

## What this means

P564 said the trained margin implies the path-norm constant. That is accurate near width 8 only. The margin gets the direction and most of the size of the width effect (β rises with width, implied and measured), but overshoots at large width. It is an approximation, not an identity.
