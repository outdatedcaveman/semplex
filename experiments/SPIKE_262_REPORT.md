# Spike 262: When does the transformer's sensitivity law form? (early dynamics)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- P387: transformer β is flat from 1,500 to 12,000 steps.
- P389: the law is not the init prior, so it is written by early training.

## Design

- **Training:** Spike 228's transformer and recipe (100 tasks × 5 seeds, Adam 3·10⁻³, torch seed 26_200), with checkpoints at steps 50, 100, 200, 400, 800 and 1,500.
- **Measured per checkpoint:**
  - fit rate;
  - β of the TV law, on checkpoints with fit ≥ 50%;
  - per run, whether its held-out completion equals its completion at 1,500 steps.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H262.1 | Transformers anneal, but early: β rises between the first fitted checkpoint and 1,500 | β_TV(1500) ≥ 1.30 · β_TV(first checkpoint with fit ≥ 50%) | β_TV(1500) ≤ β_TV(first) |
| H262.2 | Early commitment: completions stop changing soon after fitting | Among runs fitted at the first fitted checkpoint, ≤ 20% change their held-out completion by 1,500 steps | ≥ 50% change |

Anything between the bounds is NEITHER.

**Guard:** if no checkpoint before 1,500 fits at least 50% of runs, H262.1 is NO VERDICT.
