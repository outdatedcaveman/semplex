# Spike 242: Weight tying and the selection energy, with ALiBi positions (third attempt; after P366 and P367)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 236 (P366): void, because generation used untrained learned positions.
- Spike 237 (P367): position-free models could not fit.

**Fix:** ALiBi. Attention logits get a fixed bias −0.25·(t − s) for a query at t and a key at s ≤ t. It has no learned position parameters and extends to any length.

## Design

Identical to Spike 237, with two exceptions:
- the ALiBi bias is added;
- the torch seeds are 23_800 (STD) and 23_801 (LOOP).

As before:
- STD has 2 untied layers; LOOP has 1 block × 4 with tied weights.
- Both have d = 32, a single head, FF 64 tanh and pre-norm. Adam lr 3·10⁻³, 2,000 steps, 10 seeds per task.
- The tasks are Spike 233's 60 decorrelated prefixes, decided by a greedy 8-symbol continuation.
- The laws are FC and MK with ridge λ = 1.

## Hypotheses and kill criteria

These are the same as Spikes 236–237. Δ = ll(L_FC) − ll(L_MK) within each arm.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H242.1 | The untied transformer is not a description-length learner | Δ_STD ≤ 0 | Δ_STD ≥ 0.5 |
| H242.2 | Tying moves the law towards description length | Δ_LOOP − Δ_STD ≥ 0.30 | ≤ 0 |
| H242.3 | Tied models choose minimal complexity more often | share_minFC(LOOP) − share_minFC(STD) ≥ 0.10 | ≤ 0 |

Anything between the bounds is NEITHER.

**Guards** (as in Spike 237; every verdict is NO VERDICT if either fails):
- each arm fits at least 50% of runs;
- two seeds of the same task pick the same continuation at least 30% of the time.

**Caveat stated in advance:** tying is still confounded with parameter count.
