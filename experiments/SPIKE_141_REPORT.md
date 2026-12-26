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

`experiments/results/spike141.json`; raw outputs in `spike141_raw/`. 16 automata. `tf4` and `hybrid` come from Spike 128's frozen raw files.

| arm | automata fit ≥ 0.99 | mean fit | error, positions 25–30 | transfer into the GRU recipient |
|---|---|---|---|---|
| tf4 | 5 / 16 | 0.959 | 0.088 | 0.794 |
| hybrid (GRU top) | 16 / 16 | 1.000 | 0.000 | 0.998 |
| hybrid_rnn (tanh-RNN top) | **14 / 16** | 0.996 | **0.004** | **0.960** |

Per automaton, hybrid_rnn transfer ranges from 0.914 to 1.000. The lowest values are 0.914, 0.915 and 0.935 (automata 8, 331, 335).

**Note on the run.** The run was interrupted after 9 automata when the session's worker restarted, and was resumed with the same per-automaton seeds. The completed automata were skipped, not rerun. An analysis of the first 9 was written before completion and set aside, uncommitted; its verdicts are superseded by these.

### Verdicts

- **H141.1 HELD.** The ungated hybrid fits 14 of 16 automata (bar 14). The two misses are near: fit 0.982 and 0.967.
- **H141.2 HELD.** Error at positions 25–30 is 0.004 (bar ≤ 0.01).
- **H141.3 NEITHER.** Pooled transfer into the GRU recipient is 0.960, between the bars (held ≤ 0.90, broken ≥ 0.97).

### What this means

- **Any recurrence removes the transformer's depth limit.** An ungated tanh-RNN layer on top does almost what the GRU layer does for fit and late-position error. The limit of P245 is about having no recurrent state, not about gating.
- **The end state is mostly, but not fully, the shared one.** The ungated hybrid's state transfers into a GRU at 0.96, well above tf4 (0.79) but below the GRU-topped hybrid (0.998). Gating sharpens the agreement with the shared belief state without being required for most of it. Read with P244 (the ungated RNN does not share the GRU's history trace), gating matters most for *how* the state is encoded, and only a little for *which* state is reached.
- **Limits.** One recipe; a single recurrent layer; transfer measured only into GRU recipients.
