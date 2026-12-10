# Spike 211: Does the unified selection law hold in the recurrent (Nerode-state) dictionary, sharpening with training time?

**Date:** 2026-12-10 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 210 (P340: one Gibbs law of circuit cost plus kernel distance fits MLP completions at n = 4), Spike 183 (P313) and Spike 205 (P334: GRUs complete toward fewer meanings, after a brief frequency phase). **Theory:** `research/UNIFIED_THEORY.md` §4 items 1 and 3. **Gap:** U1.

## Why this test

The unified law says that the same form holds in every learner's own dictionary. For a recurrent net:
- the description cost is the number of Nerode states of the completed machine;
- the smooth, early term is frequency, i.e. the share of the output among the other states. Frequency plays the role that the kernel plays for an MLP.

The law makes two predictions here:
1. the two-term form describes GRU completions;
2. the cost term gains on the frequency term as training proceeds (β grows with time).

## Design

- **Data.** Spike 205's runs, with no new training:
  - 30 automata, built so that the fewer-meanings output and the majority output disagree;
  - 3 GRU seeds per automaton;
  - checkpoints at steps 10, 20, 30, 50, 100 and 300;
  - the soft completion at the hidden state, `frac_one`.
- **The choice.** For each case the choice is the output c ∈ {0, 1} at the hidden state.
- **Features of option c:**
  - −N_c, the number of Nerode states if q* outputs c (Spike 183's N0, N1);
  - s_c, the share of output c among the other states (Spike 183's `maj_share` for the majority output, 1 − `maj_share` otherwise).
- **Model.** P(c) ∝ exp(β·(−N_c) + κ·s_c), fitted with `cerp.loglin`. The counts are the soft completions: frac_one for c = 1, and 1 − frac_one for c = 0.
- **Held-out fitting.** Cases are split even/odd; parameters are fitted on one half and evaluated on the other, in both directions.
- **Cost share.** At each checkpoint the model is also fitted on all cases. The cost share is I(t) = β⁺·sd(ΔN) / (β⁺·sd(ΔN) + κ⁺·sd(Δs)), where x⁺ = max(x, 0) and Δ is the difference between the two options.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H211.1 | The two-term law holds in the state dictionary at step 300 | held-out nats/decision of the two-term model beats the better single-term model by ≥ 0.03 | it does not beat it (≤ 0) |
| H211.2 | Sharpening: the cost term gains on frequency with training time | Spearman ρ(t, I(t)) ≥ 0.8 over the 6 checkpoints | ρ ≤ 0 |
| H211.3 | Cost matters late: β(300) > 0 | the 95% case-bootstrap interval of β(300) (1,000 resamples) excludes 0, with β > 0 | the point estimate is β ≤ 0 |

Anything between the two bounds is NEITHER. Caveat recorded in advance: 30 cases give low power, so NEITHER is a likely outcome for H211.1.

## Commands

```
python -m experiments.spike211 analyse
```
