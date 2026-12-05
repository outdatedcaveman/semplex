# Spike 141: Is gating what carries the shared state? An ungated recurrent layer on the transformer

**Date:** 2026-12-05 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 128 (P260: one GRU layer on a depth-4 transformer fits 16/16 automata and lands in the shared GRU state, transfer 0.998) and Spike 118 (P244: GRU and LSTM share the history trace; the ungated tanh-RNN does not). **Gap:** A12.

## Why this test

Spike 128 added a *gated* recurrent layer. Two readings of it remain open:
- (a) **Any recurrence** removes the depth limit and reaches the shared belief state.
- (b) **Gating** is needed: an ungated tanh-RNN layer fixes the depth limit, but does not land in the same state.

Spike 118 showed the ungated RNN does not share the GRU's *history trace*. Whether it shares the *belief state* (P233) at the end of a sequence is the open question.

## Design

- **Arm.** `hybrid_rnn`: Spike 128's hybrid with the GRU layer replaced by a single-layer tanh RNN (`torch.nn.RNN`, 64 units). Everything else is Spike 128's: the depth-4 transformer of Spike 114, 6,000 Adam steps at lr 0.003 with cosine decay, length 30, batch 64, the same seed per automaton (10,900 + 10·id + 3) and Spike 87's 16 automata.
- **Comparison.** Spike 128's `tf4` and `hybrid` results, reused from its frozen raw files, not rerun.
- **Measures**, as in Spike 128:
  - fit (accuracy on 500 fresh sequences);
  - error at positions 25–30;
  - pooled transfer of the final hidden state into Spike 113's saved GRU recipient (Spike 111's test).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H141.1 | Any recurrence removes the learning failure | `hybrid_rnn` fits ≥ 0.99 on ≥ 14 of 16 | ≤ 5 of 16 (tf4's count) |
| H141.2 | Any recurrence removes the depth limit | error at positions 25–30 ≤ 0.01 | ≥ tf4's (0.088) |
| H141.3 | Gating is needed to land in the shared state | pooled transfer ≤ 0.90 | ≥ 0.97 |

Anything else is *neither*.

**Pre-stated reading.**
- **H141.1–2 held, H141.3 broken:** recurrence of any kind fixes the depth limit, and the end-of-sequence belief state is shared without gating. Gating then matters only for the history trace (P244).
- **H141.1–2 held, H141.3 held:** an ungated recurrence can track the state but encodes it differently. The shared state of P233 is a property of gated learners.
- **H141.1 broken:** ungated recurrence on top of attention does not learn these automata in this recipe.

## Commands

```
python -m experiments.spike141 run K/N
python -m experiments.spike141 analyse
```

## Results

(to be filled after the run)
