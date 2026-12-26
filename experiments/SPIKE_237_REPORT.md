# Spike 237: Weight tying and the selection energy in position-free causal transformers (redo of Spike 236)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 236 (P366). That test was void: generation used learned position embeddings that were never trained. Spike 236's verdicts stand as recorded.

## Design

Identical to Spike 236, with two exceptions:

- **No position embeddings (NoPE).** The causal mask alone supplies order, so no parameter goes untrained at generation.
- **Seeds.** Torch seeds 23_700 (STD) and 23_701 (LOOP).

As before:
- STD has 2 untied layers; LOOP has 1 block × 4 with tied weights.
- Both have d = 32, a single head, FF 64 tanh and pre-norm. Adam lr 3·10⁻³, 2,000 steps, 10 seeds per task.
- The tasks are Spike 233's 60 decorrelated prefixes, decided by a greedy 8-symbol continuation.
- The laws are FC and MK with ridge λ = 1.

## Hypotheses and kill criteria

These are the same as Spike 236. Δ = ll(L_FC) − ll(L_MK) within each arm.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H237.1 | The untied transformer is not a description-length learner | Δ_STD ≤ 0 | Δ_STD ≥ 0.5 |
| H237.2 | Tying moves the law towards description length | Δ_LOOP − Δ_STD ≥ 0.30 | ≤ 0 |
| H237.3 | Tied models choose minimal complexity more often | share_minFC(LOOP) − share_minFC(STD) ≥ 0.10 | ≤ 0 |

Anything between the bounds is NEITHER.

**Guards** (every verdict is NO VERDICT if either fails):
- each arm fits at least 50% of runs;
- in each arm, two seeds of the same task pick the same continuation at least 30% of the time. This catches noise-dominated continuations like Spike 236's (12–13%).

**Caveat stated in advance:** tying is still confounded with parameter count.

## Pre-verdict analysis fix

Neither arm fit the prefixes (STD 0.0%, LOOP 0.3%; training loss about 0.59 at 2,000 steps). The analysis then crashed: fitting laws on folds with no fitted runs is impossible. The fix makes `arm_stats` return early when an arm fits fewer than 50% of runs, so the pre-registered guard applies. No criterion changed.
