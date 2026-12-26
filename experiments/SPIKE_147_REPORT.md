# Spike 147: Pre-registered replication of the volume law for mechanisms (H-B, P131), with a permutation null

**Date:** 2026-12-05 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 37 (Gemini, not pre-registered; P131: within a 3-input element, AdamW isomer frequency correlates with exact weight-grid volume, Pearson r = 0.666, Spearman ρ = 0.391, top-isomer match 3/5). **Gap:** D1 (one of the remaining used Gemini results).

## Why this test

P131 is exploratory and rests on 200 seeds per element, with no chance level for the pooled correlation. It is used where the theory says the selection among minimum circuits follows parameter volume (C23's sampling caveat). This spike replicates it with fresh seeds and 5× the seeds, and adds a permutation null.

## Design

- **Measurement.** Spike 37's `run_hb_n3` (`experiments/spike11_hb_hd.py`), reimplemented with the seed and the number of seeds as parameters. Nothing else changes:
  - n = 3, elements of cost 3 (two hidden units);
  - exact integer grid volume (W = 1, h = 2, 177,147 points) per isomer, i.e. per unordered pair of distinct non-constant hidden units up to complement;
  - `cerp.learnrules` backprop, width 4, 300 steps, lr 0.05, init scale 0.5;
  - each fitted net's isomer is its effective width-2 determining pair.
- **Seeds.** 1,000 per element, seed 14,700 + f (the original used 200, seed 1,000 + f).
- **Null.** Within each element, the trained isomer frequencies are permuted across the isomers, 2,000 times (seed 14,750). The pooled Pearson r is recomputed each time; the null's 95th percentile is reported.
- **Measures:** pooled Pearson r and Spearman ρ between per-element normalised grid volume and trained frequency, top-isomer match rate, and the null.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H147.1 | Isomer frequency follows grid volume (P131 replicates) | pooled Pearson r ≥ 0.50 | ≤ 0.20 |
| H147.2 | It is above chance | r above the null's 95th percentile **and** r − null median ≥ 0.30 | r ≤ null 95th percentile |
| H147.3 | The most voluminous isomer is the most frequent | top-isomer match in ≥ 60% of elements | ≤ 20% |

Anything else is *neither*.

**Pre-stated reading.**
- **All held:** P131 moves from exploratory to supported, and the volume reading of which minimum circuit a net picks gains a replicated base at n = 3.
- **H147.1 broken:** P131 does not replicate and is marked refuted in the register. The selection among isomers is then not explained by weight-grid volume.

## Commands

```
python -m experiments.spike147 run
python -m experiments.spike147 analyse
```

## Results

`experiments/results/spike147.json`; raw outputs in `spike147_raw/rows.json`. 5 elements, 1,000 seeds each. The workers were restarted after the run had finished and been written.

| measure | value |
|---|---|
| pooled Pearson r (grid volume vs trained frequency) | **0.719** (Spike 37: 0.666) |
| pooled Spearman ρ | 0.490 (Spike 37: 0.391) |
| permutation null: median / 95th percentile | 0.122 / 0.568 |
| p (upper) | 0.0045 |
| top-isomer match | 3 / 5 (Spike 37: 3 / 5) |

### Verdicts

- **H147.1 HELD.** r = 0.719 (bar 0.50).
- **H147.2 HELD.** r is above the null's 95th percentile (0.568) and 0.597 above its median (bar 0.30).
- **H147.3 HELD.** The most voluminous isomer is the most frequent in 3 of 5 elements (bar 60%).

### What this means

- **P131 replicates under pre-registration**, with 5× the seeds and a permutation null. At n = 3, which minimum circuit (isomer) AdamW lands on follows its weight-grid volume, moderately and above chance.
- **The null is wide** (95th percentile 0.57) because only 5 elements with 2–12 isomers enter. The replication is statistically clear (p = 0.0045) but rests on a small base. The top-isomer match is only 3 of 5: volume is a tendency, not a rule.
- **Limits.** n = 3 and a W = 1 grid; the n = 4 arm of Spike 37 had no data and is not replicated here.
