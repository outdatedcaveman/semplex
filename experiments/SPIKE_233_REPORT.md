# Spike 233: Complexity against frequency on decorrelated prefixes (R1, the confound in P361–P362)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 231–232 (P361, P362). On Sturmian prefixes the true continuation is also the minimum-complexity one (95% of tasks). So "GRUs follow description length" cannot yet be told apart from "GRUs learn the rotation that generated the word". This spike removes the confound.

## Design

- **Prefixes.** Length 48, from four non-Sturmian families (numpy seed 23_300):
  - Thue–Morse factors at random offsets;
  - period-p words (p = 3..7) with one flipped symbol in the first half;
  - order-2 Markov chains with random transition probabilities in (0.1, 0.9);
  - the period-doubling morphic word at random offsets.
- **Task selection.** Candidates are drawn round-robin across the families. A candidate is kept only if no minimum-FC continuation is also an argmax of the order-3 Markov law (FC and MK as in Spike 231). Selection stops at 60 tasks.
- **Learners, decisions and fit.** Identical to Spike 231 (hidden 16, Adam lr 0.01, 2,000 steps, 10 seeds, greedy 8-symbol continuation), with torch seed 23_301.
- **Laws.** Fitted as in Spike 232: z-scored features, ridge λ = 1, even/odd task split.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H233.1 | Complexity beats frequency when they disagree | ll(L_FC) − ll(L_MK) ≥ 0.10 nats/decision | ≤ −0.10 |
| H233.2 | Complexity adds to frequency | ll(L_BOTH) − ll(L_MK) ≥ 0.10 | < 0.03 |
| H233.3 | Modal choices side with complexity | Share of fitted runs choosing a min-FC continuation, minus the share choosing a Markov-argmax continuation, ≥ 0.10 | ≤ −0.10 |

Anything between the bounds is NEITHER.

**Guard:** if fewer than 50% of GRUs fit, every verdict is NO VERDICT.
