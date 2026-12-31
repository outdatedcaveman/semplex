# Spike 373: does the growing margin predict the time course, for GD, Adam and AdamW?

**Date:** 2026-12-31 · **Status:** answered (HELD ×4) · **Follows:** Spikes 371 (P559, P560), 365–366 (P553, P554). **Gap:** U1.

Spike 371 tested one recipe at one time. Here the same rule, with no change, must cover three optimizers and a 64-fold range of steps, using only the margin measured at each.

**Prior art (AGENTS rule 9).** Shared mind and library unreachable. Read in the published PDFs: Farhang et al. (ICML 2022) §4.2, §5.1, §6.1; Peleg \& Hein (arXiv:2407.03848) abstract, §1–3. Farhang et al. match Frobenius margins between a randomly sampled net and a net trained to mimic its outputs, and still find different test accuracy at some widths. Peleg \& Hein find SGD margins grow with width while random nets do not. Neither conditions random nets on a trained net's margin. The ingredients are theirs and Mingard et al.'s; no novelty is claimed for the idea.

## Design

- **Nets.** Spike 139's 200 tasks, 20 fresh seeds (37300), Spike 365's three optimizers (GD lr 1; Adam lr 0.03; AdamW with decay 0.003). Function and normalised margin at steps 400, 1600, 6400, 25600: 12 cells.
- **m.** Per task and cell, the median of seeds 0–9 (fitted nets); scoring on seeds 10–19.
- **Prediction.** Subset simulation per task on 11 margins from 0 to that task's largest m; log probabilities are interpolated linearly to each cell's m. Two replicates.
- **β.** Measured: exp(−β·PN) fitted to each cell's nets. Implied: the same fit to the margin prior's own probabilities.
- **Re-analysis of P554.** On Spike 365's stored functions at step 25600, fit path norm and the number of essential variables together.
- **Gate.** The largest margin reached on ≥ 180 tasks; replicate TV there ≤ 0.20.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H373.1 | Margin conditioning beats the plain prior in every cell | gain ≥ 0.20 nats/run in all 12 | ≤ 0 in any |
| H373.2 | The margin tracks how sharply nets select | Pearson r(implied β, measured β) over 12 cells ≥ 0.8 | ≤ 0.3 |
| H373.3 | It explains GD against Adam | at 25600 the measured β gap GD − Adam is ≥ 0.15 in size and the implied gap has its sign | opposite signs, both ≥ 0.15 in size |
| H373.4 | The essential-variable razor is path norm, for all optimizers | coefficient with path norm included ≤ 0.5 for GD, Adam and AdamW | ≥ 1.5 for any |

Outcomes between the bounds are NEITHER. H373.4 does not depend on the gate.

> **Correction (2026-12-31, after the verdicts).** The prior-art note above is wrong in one point. Chiang et al. (ICLR 2023) already compared random and trained nets conditional on normalised loss, and Peleg & Hein (§4.1, read in full since) dispute their conclusion. The idea is theirs. See `charter/LITERATURE_REVIEW.md` §5.

## Results

Run from the pre-registration commit (2ec2682). `experiments/results/spike373.json`. **Gate met:** 200/200 tasks, replicate TV 0.152.

| cell | median margin | plain prior | margin prior | path norm, β fitted | β measured | β implied | implied, raw counts (post hoc) |
|---|---|---|---|---|---|---|---|
| gd, 400 | 0.0525 | -1.442 | -1.020 | -1.026 | 3.62 | 3.20 | 3.48 |
| gd, 1600 | 0.0535 | -1.488 | -1.013 | -0.996 | 3.73 | 3.23 | 3.53 |
| gd, 6400 | 0.0535 | -1.521 | -1.005 | -0.986 | 3.77 | 3.22 | 3.52 |
| gd, 25600 | 0.0530 | -1.542 | -1.011 | -0.984 | 3.78 | 3.20 | 3.48 |
| adam, 400 | 0.0455 | -1.502 | -1.124 | -1.108 | 3.33 | 2.87 | 3.08 |
| adam, 1600 | 0.0448 | -1.550 | -1.146 | -1.085 | 3.41 | 2.82 | 3.02 |
| adam, 6400 | 0.0424 | -1.605 | -1.185 | -1.108 | 3.33 | 2.72 | 2.90 |
| adam, 25600 | 0.0347 | -1.740 | -1.385 | -1.275 | 2.84 | 2.40 | 2.53 |
| adamw, 400 | 0.0460 | -1.500 | -1.120 | -1.096 | 3.37 | 2.90 | 3.11 |
| adamw, 1600 | 0.0467 | -1.552 | -1.137 | -1.072 | 3.45 | 2.93 | 3.15 |
| adamw, 6400 | 0.0477 | -1.630 | -1.191 | -1.107 | 3.33 | 2.95 | 3.17 |
| adamw, 25600 | 0.0453 | -1.757 | -1.300 | -1.177 | 3.11 | 2.80 | 3.00 |

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H373.1 | **HELD** | smallest gain +0.356 | ≥ 0.20 in all 12 |
| H373.2 | **HELD** | r = 0.947 | ≥ 0.8 |
| H373.3 | **HELD** | β gap GD − Adam 0.946 measured, 0.800 implied | same sign, size ≥ 0.15 |
| H373.4 | **HELD** | essential-variable coefficient with path norm −0.41 (GD), −0.22 (Adam), +0.28 (AdamW); alone 3.0–3.5 | ≤ 0.5 |

"Path norm, β fitted" is fitted on the scored runs themselves, so it is optimistic. A 10-seed histogram is too coarse to act as a ceiling here.

## The registered hypotheses hold, but the premise was wrong

**The normalised margin does not grow over this range.** It is flat under GD (0.0525–0.0535), nearly flat under AdamW, and falls by a quarter under Adam. So the title's question gets a split answer:

- **Between optimizers, and for Adam's late weakening: yes.** Adam's margin falls and its selection weakens, as implied. H373.2's correlation comes mostly from this.
- **For GD's sharpening: no.** GD's measured β rises 3.62 → 3.78 (change CI 0.01 to 0.33) while the implied β does not move (CI −0.04 to 0.01). Within GD the correlation is 0.33 over four points. Margin conditioning gives the level, not this drift.

## Post hoc (not verdicts)

Before fitting β to the margin prior, the registered code adds one count to every completion (total 1000). That puts false mass on completions with high path norm and lowers the implied β. From raw counts the implied/measured ratio is 0.87–0.96 over the 12 cells (0.82–0.90 as registered); the correlation is unchanged (0.947).
