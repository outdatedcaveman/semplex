# Spike 258: Does transformer β anneal with longer training, as in MLPs?

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** P354 and P356 (MLP β anneals with training time); P380 (transformer selection is flat after 1,500 Adam steps); `research/TRANSFORMER_BASIS.md`, prediction 4.

## Design

- **Training:** Spike 228's transformer and recipe, run to 12,000 Adam steps (torch seed 25_800), 100 tasks × 5 seeds.
- **Checkpoints:** 1,500, 4,000 and 12,000 steps.
- **Measured per checkpoint:** β of the TV law, Δ = ll(L_PN) − ll(L_TV), and seed agreement.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H258.1 | Transformer β anneals with training | β_TV(12k) ≥ 1.20 · β_TV(1.5k) | β_TV(12k) ≤ β_TV(1.5k) |
| H258.2 | The energy itself is stable in training time (it stays sensitivity) | \|Δ(12k) − Δ(1.5k)\| ≤ 0.10 | > 0.30 |

Anything between the bounds is NEITHER.

**Guard:** if any checkpoint fits fewer than 50% of runs, every verdict is NO VERDICT.

## Pre-run fix

The first launch crashed before any training on an undefined name (`RAW` instead of `OUT_RAW`, left over from adapting Spike 228's code). Fixed and relaunched; nothing else changed.
