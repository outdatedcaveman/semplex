# Spike 259: Is the transformer law an Ising model on the hypercube? Correlation structure of held-out completions

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any analysis or MLP run) · **Follows:** `research/CATEGORICAL_FRAMEWORK.md` §3.
- P(g) ∝ exp(−β·TV(g)) with fixed seen cells is a ferromagnetic Ising model, so it predicts correlations between held cells that decay with Hamming distance.
- The MLP's energy (path norm) is non-local, so it predicts flatter decay.

## Design

- **Transformers:** Spike 251's 1,200 models (the first 40 of Spike 139's tasks × 30 seeds).
- **MLPs:** trained fresh on the same 40 tasks with 30 seeds: Spike 224's GD recipe (width 32, lr 0.3, 4,000 steps, centred output, logistic), numpy seed 25_900.
- **Measurement.** For each task's 6 pairs of held cells, |Pearson correlation| of the two cells' labels across fitted seeds (pairs where either cell is constant are skipped). Pairs are grouped by Hamming distance d = 1 or d ≥ 2, and averaged within each architecture.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H259.1 | Transformer correlations are local | mean\|r\|(d = 1) − mean\|r\|(d ≥ 2) ≥ 0.10 for transformers | ≤ 0 |
| H259.2 | Transformers are more local than MLPs | ratio R = mean\|r\|(d ≥ 2) / mean\|r\|(d = 1) satisfies R_TF ≤ 0.8·R_MLP | R_TF ≥ R_MLP |

Anything between the bounds is NEITHER.

**Guard:** if either architecture has fewer than 30 usable pairs at either distance, both verdicts are NO VERDICT.
