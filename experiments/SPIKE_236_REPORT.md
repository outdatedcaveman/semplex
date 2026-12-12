# Spike 236: Does weight tying move a transformer from frequency to description length? (margin-flow theory, prediction 3; the Karpathy-100K mechanism)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 233 (P363): on decorrelated prefixes, GRUs choose minimal-complexity continuations in 81% of runs and the Markov favourite in 2.6%.
- Spikes 228 and 230 (P357, P360): standard transformers select by local smoothness.

**Theory:** `research/MARGIN_FLOW_THEORY.md`. The energy is the representation cost. Tying the weights of a looped block makes iterated, algorithm-like computations cheap, so a looped transformer should move towards description-length completions. This is the mechanism the theory proposes for Karpathy-100K (a 10-step weight-shared transformer with 100K parameters that generalises better than stories260K on a shifted held-out set). **Gaps:** U1, F2.

## Design

- **Tasks.** Spike 233's 60 decorrelated prefixes (length 48), where no minimal-factor-complexity continuation is a Markov argmax.
- **Two causal transformers.** Both have d = 32, a single head, FF 64 tanh, pre-norm, learned positions (56) and a ±1 bit embedding. Both are trained to predict the next bit on the prefix, with 10 seeds per task, Adam lr 3·10⁻³, 2,000 steps and torch seed 23_600.
  - **STD:** 2 untied layers.
  - **LOOP:** 1 block applied 4 times with tied weights.
- **Decision.** As in Spike 233: a greedy 8-symbol continuation.
- **Laws.** Fitted as in Spike 233: FC and MK costs, ridge λ = 1, even/odd split.

## Hypotheses and kill criteria

Δ = ll(L_FC) − ll(L_MK) within each arm.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H236.1 | The standard transformer is not a description-length learner on these tasks (P357 predicts local statistics) | Δ_STD ≤ 0 | Δ_STD ≥ 0.5 |
| H236.2 | Weight tying moves the law towards description length | Δ_LOOP − Δ_STD ≥ 0.30 | ≤ 0 |
| H236.3 | Tied models choose minimal complexity more often | share_minFC(LOOP) − share_minFC(STD) ≥ 0.10 | ≤ 0 |

Anything between the bounds is NEITHER.

**Guard:** if either arm fits fewer than 50% of runs, every verdict is NO VERDICT.

**Caveat stated in advance:** LOOP has fewer parameters than STD (one block instead of two), as Karpathy-100K does. Tying and parameter count are therefore confounded here, and a parameter-matched control would be a follow-up.
