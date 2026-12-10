# Spike 216: Do transformers become extractable when their positional shortcut is removed?

**Date:** 2026-12-10 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 186 (P317: transformers with learned positional embeddings fit 9 of 16 automata but are never extracted exactly; consistent with positional shortcuts), Spike 212 (P342: the mean-width certificate). **Theory:** `research/UNIFIED_THEORY.md` (the dictionary is set by the architecture; a positional dictionary makes a positional description cheap). **Gaps:** F1, U1.

## Why this test

The unified law reads P317 as a dictionary effect. With learned positional embeddings, a description indexed by position is cheap, so the selected solution need not be a small state machine. Remove the positional embeddings (causal attention only, "NoPE") and position must be computed. The law then predicts that the cheapest description of an automaton task is closer to the automaton itself, so extraction should succeed more often.

## Design

- **Changed from Spike 186:** only the positional embedding is removed. A causal mask still gives order information.
- **Unchanged:**
  - 16 automata (Spike 87);
  - 3 layers, d = 64, 4 heads, feed-forward width 256;
  - AdamW at lr 10⁻³ with weight decay 0.01, 500 warm-up steps, cosine decay, clipping at 1;
  - 12,000 steps, batch 64, length curriculum 8 → 30;
  - fit guard: accuracy ≥ 0.95 on 500 fresh length-30 strings;
  - extraction exactly as in Spikes 184 and 186 (R at K = 48; K-stability over {32, 48, 64}).
- **Seeds.** Torch and numpy seed 21_600 + id.
- **Added:** the mean-width meaning index of Spike 212, on the K = 48 machine's Moore classes.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H216.1 | Without positional embeddings, transformers that fit are extracted exactly | ≥ 3 guarded models are R-exact (Spike 186: 0 of 9) | 0 are R-exact |
| H216.2 | The stability certificate is sound on them | ≥ 80% of stable guarded models are R-exact (NO VERDICT if < 3 are stable) | < 50% |
| H216.3 | The mean-width index separates exact from inexact among guarded models | AUC ≥ 0.80 (NO VERDICT if either class has < 2 models) | AUC ≤ 0.60 |

Anything between the two bounds is NEITHER. If fewer than 5 models pass the fit guard, every hypothesis is NO VERDICT.

## Commands

```
python -m experiments.spike216 run 0/4 & … run 3/4
python -m experiments.spike216 analyse
```
