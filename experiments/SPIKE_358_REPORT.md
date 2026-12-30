# Spike 358: does post-fit drift move completions toward fewer essential variables?

**Date:** 2026-12-30 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 357 (P543: the extra essential-variable razor grows with training after nets already fit; plain GD gives the strongest).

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

(to be filled after the run)
