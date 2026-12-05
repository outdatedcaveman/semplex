# Spike 142: Pre-registered replication of width compression (H-D, P132), with a chance null

**Date:** 2026-12-05 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 37 (Gemini, not pre-registered; P132: under width compression 85.8–88.6% of active units are clean members or exact coarsenings of a minimal determining set; folded units rise to 33.6% above the minimum width). **Gaps:** D1 (replicate Gemini's unregistered results; this is the one D1 names) and A9. This is the basin switch AGENTS rule 6 asks for after Spikes 122–141.

## Why this test

P132 is exploratory: Gemini ran it without pre-registration. It also has no chance level. A random linear threshold unit at n = 4 may often be a coarsening of *some* minimal determining set already, so 86% could be close to chance. This spike replicates the measurement with fresh seeds, on the same and on new target functions, and adds a null.

## Design

- **Measurement.** Spike 37's H-D procedure (`experiments/spike11_hb_hd.py:run_hd`), reimplemented with the seed and the element list as parameters. Nothing else changes:
  - n = 4, full truth tables, `cerp.learnrules` backprop, lr 0.05, 350 steps, init scale 0.5;
  - widths H ∈ {1, 2, 3, 4, 6, 8, 12, 16};
  - units are binarised by sign of pre-activation and canonicalised up to complement;
  - classes are clean / coarsening / folded / constant, against the minimal determining sets Ω*:
    - for w* = 2, exact over all LTF pairs;
    - for w* = 3, the atlas witness plus the sets found by H ≥ 8 runs.
- **Arms.** 50 seeds each, seed base 14,200 (the original used 20 seeds, base 3,000).
  - **A (same elements):** Spike 37's 10 elements, i.e. the first 4 atlas exhibits of cost 3 (w* = 2) and the first 6 of cost 4 (w* = 3).
  - **B (new elements):** the next 4 exhibits of cost 3 and the next 6 of cost 4.
- **Null.** Every active trained unit is replaced by a uniformly drawn LTF (up to complement, from `atlas.ltfs(4)`), seed 14,250, and classified the same way against the same Ω*.
- **Measures, per arm and regime** (below/at = H ≤ w*, above = H > w*):
  - `cc` = (clean + coarsening) / active;
  - `folded` = folded / active;
  - `cc_null`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H142.1 | P132 replicates: compressed nets keep clean or coarsened units | `cc`(H ≤ w*) ≥ 0.80 in both arms | ≤ 0.70 in either arm |
| H142.2 | Folding rises with excess width | `folded`(above) − `folded`(H ≤ w*) ≥ +0.10 in both arms | ≤ 0 in either |
| H142.3 | The compressed-net figure is above chance | pooled `cc`(H ≤ w*) − `cc_null`(H ≤ w*) ≥ +0.20 | ≤ +0.05 |

Anything else is *neither*.

**Pre-stated reading.**
- **All held:** P132 moves from exploratory to supported, with a chance level attached, and D1's width-compression item closes.
- **H142.1 held, H142.3 broken:** the 86% is mostly what any threshold unit would score against these Ω*. P132 is then true but uninformative, and gets corrected in the register.
- **H142.1 broken:** P132 does not replicate and is marked refuted.

## Commands

```
python -m experiments.spike142 run
python -m experiments.spike142 analyse
```

## Results

(to be filled after the run)
