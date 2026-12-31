# Spike 373: does the growing margin predict the time course, for GD, Adam and AdamW?

**Date:** 2026-12-31 · **Status:** pre-registered · **Follows:** Spikes 371 (P559, P560), 365–366 (P553, P554). **Gap:** U1.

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

## Results

(to be filled after the run)
