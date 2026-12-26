# Spike 254: Choosing pretraining by edit cost on real data (F2; basin switch)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 248 (P377): the edit cost (path norm of the correction to a pretrained function) predicts which completions a pretrained net chooses.
- Spike 229 (P358): a generic inherited prior does not help on real data.

**Why now:** rule 6. Spikes 227–253 were almost all on U1; this is the F2 front. **The lever the law implies:** pretraining helps when the task is a cheap edit of what the net already computes. So among candidate donors, the one with the lowest edit cost on the task's seen data should transfer best.

## Design

- **Tasks.** Spike 101's six real datasets × 40 splits (n = 6, cached `spike101_raw/tasks.json`).
- **Donors.** For dataset d, the other five datasets' functions, each on its own observed cells (leave one dataset out). Each donor is pretrained with Spike 36's recipe (tanh width 8, Adam lr 0.03, out 0.5, 3,000 steps, 10 seeds, numpy seed 25_400 + donor index).
- **Edit cost E(d, s, e).** For split s and donor e, averaged over the 10 donor seeds: the minimum ℓ₁ path norm (tanh dictionary at n = 6, 1,000 directions × 4 scales, seed 25_401) of a correction that, added to the donor net's output, fits the split's seen labels with margin 1.
- **Fine-tuning.** For every split and every donor, the 10 pretrained nets are fine-tuned on the split's seen cells (same recipe, fresh Adam state).
- **Metric.** Held-out accuracy on the held cells against the dataset's majority-vote truth.
- **Arms per split:**
  - **SELECTED:** the donor with the smallest E;
  - **RANDOM:** one of the five donors drawn uniformly (numpy seed 25_402);
  - **FRESH:** Spike 101's random-init nets.

## Hypotheses and kill criteria

Δ is computed per dataset, pooled over its splits.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H254.1 | Edit-cost-selected pretraining beats fresh training | Δ(SELECTED − FRESH) ≥ 0.01 in ≥ 4 of 6 datasets | ≤ 0 in ≥ 3 of 6 |
| H254.2 | Selection beats a random donor | Δ(SELECTED − RANDOM) ≥ 0.01 in ≥ 4 of 6 | ≤ 0 in ≥ 3 of 6 |
| H254.3 | The edit cost predicts transfer | Within-split Spearman ρ(E, accuracy) over the 5 donors, averaged over splits, ≤ −0.30 | ≥ 0 |

Anything between the bounds is NEITHER.

**Guard:** if any arm fits fewer than 80% of runs, every verdict is NO VERDICT.
