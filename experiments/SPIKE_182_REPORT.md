# Spike 182: In the low-data regime, does the Nerode-minimised extraction generalise better than the network it came from?

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 180–181 (P307, P308: Nerode refinement extracts exact automata, and K-stability certifies them; but fully trained GRUs need no repair, since they are exact to length 480). **Front:** applications (ML training: a cheap post-hoc Occam step). **Gaps:** F2 (new).

## Why this test

The programme's core finding is that generalisation follows the *fewest meanings / smallest circuit* consistent with the data. In automata, Moore minimisation of a network's behaviour is that Occam step made explicit: it merges every pair of behaviours the network does not tell apart.

Where data are scarce, networks interpolate the seen strings and drift elsewhere. The prediction: extract the network's behaviour on *unlabelled* strings (no extra labels), quantise, and minimise. The resulting machine then (a) fixes the network's drift off the training support and (b) is more accurate than the network on fresh strings. If so, this is a label-free post-training step that improves accuracy: *Nerode distillation*.

## Design

- **Automata.** Spike 87's 16.
- **Training.**
  - N ∈ {8, 32} labelled strings of length 30, fixed per run (seed 18,200 + 10·id + N + s).
  - 2 seeds s ∈ {0, 1}, giving 64 runs.
  - GRU-64, Adam lr 0.003, 1,500 full-batch steps on the fixed set (cosine schedule).
- **Extraction.** Spike 180's procedure (K = 48, majority rules, Moore minimisation) on 400 *unlabelled* random strings, reading the network's own outputs. No labels are used beyond the N training strings.
- **Test.** 300 fresh strings at T = 30 and T = 120. Score per-position accuracy of the network and of the machine against the truth.
- **Cells.** A run is *informative* if the network's T = 30 test accuracy is < 0.99.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H182.1 | Minimising the network's behaviour improves held-out accuracy | over informative runs, mean(machine − network) at T = 30 ≥ 0.01, and machine ≥ network in ≥ 70% of them | mean ≤ −0.01 |
| H182.2 | …and more so at length | over informative runs, mean(machine − network) at T = 120 ≥ 0.02 | mean ≤ 0 |

Anything else is *neither*. **Guard.** Fewer than 12 informative runs → NO VERDICT for both.

**Pre-stated reading.**
- **Held:** a label-free, post-hoc, theory-derived step makes small-data sequence models more accurate. That is a direct use of "fewer meanings" in training practice.
- **Broken:** majority-vote quantisation destroys more than minimisation repairs. At low data the network's continuous state carries information the discrete quotient loses. That would itself bound the Occam account: the network is *not* a noisy version of its minimal quotient.

## Commands

```
python -m experiments.spike182 run
python -m experiments.spike182 analyse
```

## Pre-verdict note (resume)

A worker restart interrupted the run after 33 of 64 runs. `run` now skips runs already in `rows.json`. Every run is seeded deterministically by (id, N, s), so resuming does not change any result. The criteria are unchanged.
