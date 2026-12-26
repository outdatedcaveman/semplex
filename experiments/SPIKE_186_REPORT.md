# Spike 186: Certified extraction from transformers trained to fit

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 184 (P315: with the GRU recipe, 2-layer transformers fit only 5 of 16 automata, so no verdict). **Front:** applications, F1. **Gaps:** F1.

## Why this test

Spike 184 could not test extraction on transformers because they underfit. This spike changes only the training, to get transformers that fit, and keeps the extraction and the criteria of Spike 184 unchanged:
- 3 layers, d = 64, feed-forward width 256;
- AdamW at lr 10⁻³ with weight decay 0.01, 500 warm-up steps, then cosine decay, gradient clipping at 1;
- 12,000 steps, batch 64;
- a length curriculum from 8 to 30 over the first half of training.

Transformers are known to solve automata at fixed length by positional "shortcuts" (Liu et al. 2023) rather than by tracking the state. If they do here, the extracted machine will be large or unstable even where the fit is perfect. That outcome would itself be an interpretability finding: the certificate would tell us that the model is not running the automaton.

## Design

- **Models.** One transformer per Spike 87 automaton, seed 18,600 + id; 16 models.
- **Fit guard.** Accuracy ≥ 0.95 on 500 fresh length-30 strings.
- **Extraction and scoring.** Identical to Spike 184: positions as points, successors by letter substitution, a virtual start, R at K = 48, B by silhouette, and K-stability over {32, 48, 64}.

## Hypotheses and kill criteria

These are Spike 184's criteria.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H186.1 | Nerode refinement extracts transformers' automata | R exact in ≥ 75% of guarded models | ≤ 40% |
| H186.2 | …better than geometric clustering | R exact − B exact ≥ 4 | ≤ 0 |
| H186.3 | K-stability certifies it | ≥ 90% of stable models exact (≥ 6 stable) | < 70% |

Anything else is *neither*.

**Guards.**
- Fewer than 8 guarded models → NO VERDICT for all three.
- Fewer than 6 stable models → NO VERDICT for H186.3.

**Pre-stated reading.**
- **H186.1 held:** certified extraction is architecture-agnostic.
- **H186.1 broken with good fit:** fitted transformers do not implement a small machine on their states. With stability absent, the certificate correctly reports that the model uses a shortcut, which is a useful negative diagnosis.

## Commands

```
python -m experiments.spike186 run K/N
python -m experiments.spike186 analyse
```
