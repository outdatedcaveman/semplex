# Spike 213: A label-free model selector derived from the selection law, on six real datasets

**Date:** 2026-12-10 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 135 (P258): the reduced flow predicts real-data nets at the seed ceiling on 5 of 6 datasets;
- Spikes 182, 187, 193 and 195 (P312, P318, P323, P325): hard interventions (exact minimisation, forced merging) do not help.

**Theory:** `research/UNIFIED_THEORY.md` §4 item 5. A theory-derived step can help only if it is soft and works in the learner's own dictionary. **Gap:** F2. Its closing criterion: a theory-derived label-free selector beats the standard alternative on real data.

## Why this test

Under the unified law, each trained seed is a sample from the learner's selection distribution, and the reduced flow estimates that distribution's mode *without using the seeds*. So a label-free selector follows: among the trained seeds, pick the one that agrees most with the flow's consensus on the unlabelled held-out cells.

The standard label-free alternative uses the seeds alone: pick the seed most central to the others, i.e. the one with the highest agreement with the seed majority. The flow selector can beat it only if the flow's estimate of the mode is better than the noisy one the 10 seeds provide.

## Design

- **Data.** Spike 101's six real datasets (Breast Cancer, Wine, Digits, Diabetes, credit-g, Pima). Each is binarised to its 6 most label-correlated features, giving 64 cells, with 40 splits per dataset and 75% of the observed cells seen.
- **Nets.** The 10 saved tanh nets (width 8) per split; only fitted ones are used, and only splits with ≥ 6 fitted nets.
- **Truth.** On the held-out observed cells, the majority label of the data rows in the cell (Spike 101's f).
- **Flow.** Spike 132's reduced model (`S132.run_model`), 5 seeds, seed 21_300 + dataset index. A new seed, so the result is not tied to Spike 135's runs.
- **Selectors.** Each picks one fitted net per split, using no held-out labels:
  - **random:** the expected accuracy over fitted nets;
  - **centrality:** the net with the highest agreement with the majority of the *other* fitted nets on held-out cells;
  - **flow (theory):** the net with the highest agreement with the flow consensus (mean of flow seeds > 0.5) on held-out cells.
  - Ties go to the lowest index.
- **Metric.** Accuracy against truth on held-out cells, averaged over splits for each dataset.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H213.1 | The flow selector beats a random seed | flow − random ≥ +0.01 in ≥ 4 of 6 datasets | flow − random ≤ 0 in ≥ 4 of 6 |
| H213.2 | It beats the standard label-free alternative (F2 closing test) | pooled over datasets (mean of per-dataset differences), flow − centrality ≥ +0.005, with a split-bootstrap 95% CI (1,000 resamples, stratified by dataset) excluding 0 | the pooled difference is ≤ 0 |

Anything between the two bounds is NEITHER. The prediction is recorded honestly in advance: the law says the flow sits at the seed ceiling (P258), so the flow and centrality may tie, and H213.2 NEITHER or BROKEN is a live outcome.

## Commands

```
python -m experiments.spike213 run
python -m experiments.spike213 analyse
```
