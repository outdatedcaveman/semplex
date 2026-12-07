# Spike 195: Label-free model selection: pick the network whose extracted machine is smallest

**Date:** 2026-12-07 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 182, 187 and 193 (P312, P318, P323: three attempts to turn Nerode structure into a training *loss* failed) and Spike 183 (P313: learners prefer fewer meanings). **Front:** applications, F2. **Gaps:** F2.

## Why this test

Losses that contract hidden states fight the readout. The theory may still be useful as a *selector*. With few labels and no validation set, which of several trained candidates should one deploy?

The Occam principle over meanings says: the one whose behaviour is the smallest machine. The size of the Moore-minimised extraction (Spike 180's procedure) needs no labels beyond the training set. If it identifies the best generaliser, that is a practical, label-free model-selection rule.

## Design

- **Automata.** Spike 87's 16.
- **Data.** One labelled set per automaton: 16 strings of length 30 (seed 19,500 + id).
- **Candidates.** 6 GRU-64s per automaton, trained on the same set with Adam 0.003 (cosine): steps ∈ {300, 1500, 4000} × init seed ∈ {0, 1} (seed 19,500 + 10·id + s).
- **Label-free score.** The size of the minimised machine extracted at K = 48 from 400 unlabelled strings.
- **Selection rules.**
  - *select:* the candidate with the smallest extracted machine (ties averaged).
  - *random:* the mean over candidates.
  - *min-train-loss:* the candidate with the lowest final training loss (ties averaged). This is the usual label-only default.
- **Score.** The chosen candidate's per-position accuracy on 300 fresh length-30 strings.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H195.1 | The smallest extracted machine picks better generalisers | mean over automata of acc(select) − acc(random) ≥ +0.02 | ≤ 0 |
| H195.2 | …better than the training-loss default | mean acc(select) − acc(min-train-loss) ≥ +0.01 | ≤ 0 |

Anything else is *neither*.

## Commands

```
python -m experiments.spike195 run K/N
python -m experiments.spike195 analyse
```
