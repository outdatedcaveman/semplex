# Spike 378: does the normalised margin set the path-norm law's sharpness in regimes the relation was not fitted on?

**Date:** 2027-01-02 · **Status:** answered (BROKEN ×3, NEITHER ×1) · **Follows:** Spikes 376 (raw-margin law broken), 238 and 234 (P368, P364), 222 (P352). **Gap:** U1.

Spike 376 refuted the raw-margin law. Post hoc, over its 26 distinct cells, β follows the *normalised* seen margin μ (minimum margin over path norm; median over fitted nets): rank correlation 0.90, and

**β = exp(3.1956)·μ^0.6487**, largest log residual 0.12.

The same curve also matches Spike 373's 12 cells within about 6 %, but those repeat settings it was fitted on. Here it is frozen and sent to regimes where β is known to move for other reasons: label smoothing and squared loss (where the *raw* margin explained β under GD), initial weight scale, and weight decay. The raw-margin law is the rival, frozen as in Spike 376.

**Searches (AGENTS rule 9).** Knowledge graph, `knowledge_research` on what sets the sharpness of the implicit bias: coverage reported low (0.34); the one relevant paper is Portilheiro et al. (arXiv:2611.27889), already tested here as an account of the Occam pull and refuted (P226). Library references on margin, width and path norm: Ji & Telgarsky 2020, Neyshabur et al. 2017, Razin & Cohen 2020 (titles only). No novelty is claimed.

## Design

- **Tasks.** 200 fresh n = 4 functions (none in Spikes 139, 369, 375, 376), 12 of 16 cells seen. 20 seeds, width 16, 3000 steps.
- **GD arms** (lr 1, init std 0.5, logistic loss unless stated): label smoothing ε = 0.2, 0.05, 0.01; squared loss on ±1 targets (lr 0.1); first-layer init std 0.25 and 1.0; output init std 2.0.
- **Adam arms** (decoupled decay): wd 0.1; wd 0.3; lr 0.003 with wd 0.03.
- Arms with fit rate < 0.5 are excluded and listed. **Gate:** at least 7 of 10 arms remain; otherwise all verdicts are NEITHER.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H378.1 | The frozen normalised-margin law predicts β everywhere | max relative error ≤ 0.10 | any > 0.25 |
| H378.2 | It beats a constant β | mean error ≤ half that of 3.2557 | ≥ that of the constant |
| H378.3 | It beats the raw-margin law | mean error ≤ half of it | ≥ it |
| H378.4 | β is ordered by μ | Spearman ≥ 0.8 across arms | ≤ 0.4 |

Outcomes between the bounds are NEITHER.

## Results

Run from the pre-registration commit (3c19f15). `experiments/results/spike378.json`. **Gate met:** all 10 arms fit (rate 1.00).

| arm | β measured (95 % CI) | normalised-margin law | raw-margin law | μ | raw m |
|---|---|---|---|---|---|
| smooth_0.2 | 2.34 (2.23–2.46) | 3.97 | 1.98 | 0.0608 | 2.2 |
| smooth_0.05 | 2.91 (2.74–3.11) | 4.13 | 2.48 | 0.0645 | 3.7 |
| smooth_0.01 | 3.43 (3.24–3.66) | 4.17 | 2.84 | 0.0656 | 5.3 |
| squared | 1.56 (1.46–1.66) | 3.47 | 1.20 | 0.0493 | 1.0 |
| gd_init_0.25 | 5.15 (4.61–5.76) | 4.04 | 3.37 | 0.0625 | 9.0 |
| gd_init_1.0 | 2.84 (2.67–3.00) | 3.52 | 3.36 | 0.0505 | 9.0 |
| gd_out_2.0 | 2.99 (2.75–3.23) | 3.83 | 3.40 | 0.0574 | 9.3 |
| adam_wd_0.1 | 4.23 (3.94–4.60) | 4.01 | 3.23 | 0.0617 | 7.8 |
| adam_wd_0.3 | 4.67 (4.30–5.14) | 4.12 | 3.03 | 0.0643 | 6.4 |
| adam_lr_0.003 | 3.81 (3.57–4.08) | 3.95 | 3.19 | 0.0602 | 7.5 |

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H378.1 | **BROKEN** | largest error 1.22 (squared loss) | held ≤ 0.10; broken > 0.25 |
| H378.2 | **BROKEN** | mean error 0.350, constant 0.293 | held ≤ half; broken ≥ it |
| H378.3 | **BROKEN** | mean error 0.350, raw-margin law 0.213 | held ≤ half; broken ≥ it |
| H378.4 | **NEITHER** | Spearman 0.53 | held ≥ 0.8; broken ≤ 0.4 |

## What this means

- **No single margin statistic sets β.** The normalised margin follows β across width and optimizer and misses label smoothing and squared loss, where μ hardly moves while β halves. The raw margin does the reverse (Spike 376). Each was found post hoc in one family and failed in the next.
- The three Adam arms are predicted within 0.12; the failures are all under GD.
- β ranges from 1.56 to 5.15 here. The path-norm *form* still fits (one parameter per arm), but 3.26 is a property of one recipe.
- A two-variable law in μ and m is the obvious next guess. It would be a third post hoc fit, so it is **not** claimed and U1 rests here (AGENTS rule 6).
