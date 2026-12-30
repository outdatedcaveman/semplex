# Spike 350: is the essential-variable razor present in every training regime?

**Date:** 2026-12-30 · **Status:** pre-registered (this commit, before any analysis) · **Follows:** Spike 348 (P529: beyond cost and kernel, nets avoid completions with more essential variables, at θ_nv ≈ 3 nats per variable); Spikes 214 (P344, laziness) and 215 (P345, width).

## Question

Spike 348 found a third term in the unified selection law, from one set of nets (Spike 139's). The law claims that its parameters are properties of the learner. So:
- the razor term should be present in every regime;
- its weight should move with the regime in an interpretable way.

**Laziness.** Spike 214 showed that laziness moves weight from cost to kernel: β falls from 1.86 to 1.49 as α goes 1 → 30. If the essential-variable razor is a rich-regime effect, like the cost term, θ_nv should fall with α too. This is the registered direction. The kernel completion may already encode part of it, which would make the fall clean.

**Width.** Spike 215 found β nearly constant in width. If the razor is a property of the learner family, θ_nv should be width-stable too.

The GRU dictionary of Spike 211 has no essential-variable analogue (each choice is one output bit of an automaton), so it is not used.

## Design

- **Data.** No new training.
  - Spike 214's runs at α ∈ {1, 3, 10, 30}.
  - Spike 215's raw runs at widths 4, 16 and 32. Widths 8 and 64 have no raw run file on disk, so they are not used.
  - All are on Spike 139's 200 tasks at n = 4, with 16 completions each. Checked before registration: 1992–2000 fitted net runs per regime.
- **Features.**
  - C: the atlas cost;
  - K: the kernel distance;
  - nv: the number of essential variables of the completion, from the ANF as in Spike 348.
- **Models.** M4 (−C, −K) and V (−C, −K, −nv), fitted by exact Newton (`cerp/loglin.py`).
  - Gain: the held-out log-likelihood difference V − M4, with even/odd task folds as in Spikes 210 and 348.
  - θ_nv: fitted on all tasks.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H350.1 | The razor term is present in every regime | gain ≥ 0.02 nats/run in all 7 regimes | gain ≤ 0.005 in ≥ 2 regimes |
| H350.2 | Laziness weakens the razor | Spearman ρ(α, θ_nv) ≤ −0.8 | ρ ≥ 0 |
| H350.3 | Width does not change it | max/min of θ_nv over the 3 widths ≤ 1.25 | > 1.5 |

Outcomes between the bounds are NEITHER.

## Results

(to be filled after the analysis)
