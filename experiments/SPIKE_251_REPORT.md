# Spike 251: Transformers with 30 seeds per task: is there task-specific structure beyond the cost laws?

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 244 (P374). With 5 seeds per task, a leave-one-seed-out predictor scored below every cost law, but 4 other seeds is too few to estimate a per-task distribution over 16 candidates.

## Design

- **Training.** Spike 228's transformer and recipe on the first 40 of Spike 139's tasks, with 30 seeds per task (torch seed 25_100; 1,200 models).
- **Laws.** L_TV, L_MS and the adaptive Hamming smoother (ℓ grid as in Spike 244), with held-out ll per run on an even/odd task split.
- **Ceiling.** The leave-one-seed-out per-task predictor (add-½ over 16 candidates), now from 29 other seeds.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H251.1 | Transformer completions carry task-specific structure no cost law captures | ceiling − max(laws) ≥ 0.30 nats/run | < 0.10 |
| H251.2 | The law is stable in sample size | β of L_TV with 30 seeds within 20% of Spike 228's 5-seed β, on the same 40 tasks | > 40% apart |

Anything between the bounds is NEITHER.

**Guard:** if fewer than 50% of models fit, every verdict is NO VERDICT.
