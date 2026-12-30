# Spike 358: does post-fit drift move completions toward fewer essential variables?

**Date:** 2026-12-30 · **Status:** answered (HELD ×3) · **Follows:** Spike 357 (P543: the extra essential-variable razor grows with training after nets already fit; plain GD gives the strongest).

## Question

P543 is a statement about distributions: the fitted law sharpens with training. The direct mechanism behind it would be individual nets whose completion changes after they first fit, toward completions with fewer essential variables. This spike tracks each net's function through training to see whether that happens.

## Design

- **Training.** Spike 139's recipe with plain GD: lr 1.0, weight decay 0, as in Spike 357's GD cell, on new seeds. Spike 139's 200 tasks, 10 seeds per task (2000 nets).
- **Recording.** Each net's function at steps 25, 50, 100, 200, 400, 800, 1600, 3200, 6400 and 10000.
- **First fit.** The first checkpoint at which the net agrees with all 12 seen labels.
- **Analysed nets.** Nets that are fitted at the first-fit checkpoint and still fitted at step 10000. A completion "changes" if the function at 10000 differs from the function at first fit.
- **nv** is the number of essential variables, as in Spikes 348–357.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H358.1 | Completions keep moving after fitting | ≥ 5 % of analysed nets change completion between first fit and step 10000 | < 1 % |
| H358.2 | Post-fit moves reduce essential variables | among changed nets, (nv down) ≥ 2 × (nv up), with ≥ 20 down-moves | down ≤ up |
| H358.3 | The fitted population loses essential variables over training | mean nv at step 10000 < mean nv at first fit − 0.02 | mean nv at 10000 ≥ mean at first fit |

Outcomes between the bounds are NEITHER.

## Results

Run on 2026-12-30, from the commit pre-registering this report (6130f5f). All 2000 nets fit by their first checkpoint and stay fitted at step 10000. Results file: `experiments/results/spike358.json`; raw functions per checkpoint in `experiments/results/spike358_raw.json`.

| quantity | value |
|---|---|
| nets whose completion changes after first fit | 940 of 2000 (47%) |
| … of which nv goes down / up / unchanged | **81 / 1** / 858 |
| mean nv at first fit → step 10000 | 3.9515 → 3.9090 |

Mean nv among fitted nets, by step: 25: 3.932, 50: 3.940, 100: 3.924, 200: 3.913, 400: 3.912, 800: 3.912, 1600: 3.911, 3200: 3.910, 6400: 3.909, 10000: 3.909.

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H358.1 | **HELD** | 47% change | ≥ 5 % |
| H358.2 | **HELD** | down 81, up 1 | down ≥ 2·up and ≥ 20 |
| H358.3 | **HELD** | 3.951 → 3.909 | drop > 0.02 |

**Post-hoc check (not registered): threshold cost.** Among the 940 changed completions, atlas cost goes down in 59, up in 123 and is unchanged in 758. The mean cost rises from 2.884 to 2.916.

## What this means

- **The post-fit razor is a direct, nearly one-way drift.**
  - After fitting, the unseen outputs of almost half the nets keep changing under plain GD.
  - When a change alters how many inputs the completion depends on, it removes one: 81 to 1.
  - This is the mechanism behind P543's growing θ_nv: it is individual nets dropping variables, not a re-weighting across nets.
- **The drift targets essential variables, not circuit cost.** The same changes slightly *raise* threshold cost (123 up, 59 down). This matches Spike 357, where β_extra did not grow with training while θ_nv did.
  - So the unified law's two training-added terms have different origins. The cost term is set early, by fitting. The variable term keeps growing, by post-fit implicit bias.
- **Reading.** After the seen labels are fitted, CE keeps pushing margins on the 12 seen inputs. Hidden units realign toward directions that separate the seen data with the fewest inputs. Unseen outputs that depended on an extra input lose that dependence.
- **Next.** Measure first-layer weight norms per input through training, to see the realignment directly. The analytic route would be the max-margin limit of CE gradient flow restricted to the seen inputs.

