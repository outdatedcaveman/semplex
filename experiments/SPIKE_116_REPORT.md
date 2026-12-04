# Spike 116: Does the shared history refinement shrink with longer training or weight decay?

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 113 (P237: 36% of GRU hidden variance lies within minimal states, 71% of it the last two letters, shared across learners with R² 0.74). **Gap:** A12 (closure, C32).

## Why

The recent-history refinement carries no predictive information beyond the minimal state. If learning compresses toward the minimal automaton over time (a closure law), the refinement should shrink with longer training or with weight decay. If it persists, it is a stable part of the learned representation, plausibly the input-driven transient of the recurrent update.

## Design

- **Automata and GRUs.** Spike 113's automata and GRU recipe, two seeds each (Spike 113's seeds).
- **Arms.**
  - `long`: 18,000 steps instead of 6,000 (cosine schedule over 18,000).
  - `wd`: 6,000 steps with AdamW, weight decay 0.1.
- **Baseline.** Spike 113's values for the same automata and seeds.
- **Measures.** Exactly Spike 113's: collapse (within-state variance share, mean of the two seeds), last-two-letter share, and the residual shared across seeds (R²). Only automata where both seeds fit ≥ 0.99 in both the arm and the baseline.

## Hypotheses

The ratio is collapse in the arm over collapse in the baseline, median over automata.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H116.1 | Longer training compresses toward the minimal automaton | median ratio ≤ 0.7 | ≥ 1.0 |
| H116.2 | Weight decay compresses toward the minimal automaton | median ratio ≤ 0.7 | ≥ 1.0 |
| H116.3 | Whatever refinement remains is still shared across learners | min over arms of median shared R² ≥ 0.5 | ≤ 0.2 |

Anything else is *neither*.

## Results

`experiments/results/spike116.json`: 16 automata; all seeds fit in every arm.

| arm | collapse (baseline 0.358) | ratio to baseline (median) | shared residual R² | last-two-letter share |
|---|---|---|---|---|
| 18,000 steps | 0.320 | 0.976 | 0.714 | 0.711 |
| weight decay 0.1 | 0.365 | 1.035 | 0.803 | 0.706 |

**Verdicts.**
- H116.1 NEITHER: three times longer training shrinks collapse by only 2%.
- H116.2 BROKEN: with weight decay the ratio is 1.04.
- H116.3 HELD: the residual stays shared (R² 0.71–0.80).

**Reading.**
- The history refinement does not compress away. Tripling training or adding weight decay leaves about a third of hidden variance within minimal states, still 71% recent history, and still common to independently trained learners (more so under weight decay: 0.80).
- So it is a stable, learner-invariant part of the representation, not a transient of unfinished training.
- The minimal automaton is a coarse-graining of what networks learn, not its endpoint (refines C32).
