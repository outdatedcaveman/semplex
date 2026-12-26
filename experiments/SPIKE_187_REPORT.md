# Spike 187: A soft Nerode-consistency regulariser for low-data sequence learning

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 182 (P312: *exact* minimisation of a low-data GRU's behaviour lowers its accuracy, −0.018) and Spike 183 (P313: learners prefer fewer meanings). **Front:** applications, F2 (training). **Gaps:** F2.

## Why this test

Spike 182 projected a trained network onto its minimal quotient after training, and lost information. Spike 183 shows the learner's own preference for fewer meanings is real but soft. So the next step pushes *softly, during training*, in the learner's own terms.

On unlabelled strings, find pairs of hidden states that the network itself currently treats as equivalent, meaning its predicted outputs on random continuations nearly agree. Then pull those pairs together in hidden space. This is a differentiable, label-free Myhill–Nerode merge. By P303, it should sharpen the semantic geometry and stop off-support states from drifting between meanings.

## Design

- **Setting.** Spike 182's: 16 automata, N ∈ {8, 32} labelled strings of length 30, 2 seeds, GRU-64, Adam 0.003 with cosine schedule, 1,500 full-batch steps. The seeds are identical to Spike 182's.
- **Arms.**
  - *plain:* Spike 182's training.
  - *nerode:* plain + λ·L_N, with λ = 0.5. At each step:
    1. Take 48 unlabelled strings, a random cut t ∈ [5, 29], and the hidden states h at t.
    2. Compute each state's behaviour: the network's output probabilities on 4 random suffixes of length 6 (no gradient).
    3. Pairs whose mean absolute behaviour difference is < 0.1 are *equivalent*.
    4. L_N is the mean squared hidden distance over equivalent pairs, divided by the mean over all pairs (scale-free, so the loss cannot be lowered by shrinking the whole space).
  - *random (control):* the same loss and λ on the same number of *random* pairs. This controls for any generic contraction effect.
- **Score.** Per-position accuracy on 300 fresh strings at T = 30 and T = 120.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H187.1 | Soft Nerode merging improves low-data generalisation | mean(nerode − plain) at T = 30 ≥ +0.02, with nerode > plain in ≥ 60% of the 64 runs | mean ≤ 0 |
| H187.2 | …because of *which* states are merged, not contraction per se | mean(nerode − random) at T = 30 ≥ +0.01 | ≤ 0 |

Anything else is *neither*. λ, ε and the suffix design are fixed here and not tuned.

**Pre-stated reading.**
- **Both held:** a theory-derived, label-free regulariser improves training at low data. That is a first positive for F2.
- **H187.1 held, H187.2 broken:** any contraction helps. The Nerode selection adds nothing.
- **H187.1 broken:** merging the network's *own* current equivalences reinforces its early mistakes. The soft Occam bias needs a source of meaning beyond the net itself.

## Commands

```
python -m experiments.spike187 run K/N
python -m experiments.spike187 analyse
```

## Pre-verdict fix (measurement bug)

The first launch defined equivalence as a *mean* absolute behaviour difference < 0.1 over all suffix positions. Outputs forget the start state within a few letters, so almost all pairs counted as equivalent. The *nerode* and *random* arms then pulled nearly the same pairs and gave identical accuracies (first 2 runs). The run was stopped, and its outputs were kept outside the repository.

Equivalence is now the probe version of Nerode equivalence: the network's predicted signs agree at **every** probe position (4 suffixes × 6 letters). This removes ε. Nothing else changed, and no verdict had been computed.

## Second pre-verdict fix (degenerate selection)

With the all-probes sign rule, a low-data network gives identical output signs on every probe for essentially all states. Instrumented on automaton 74 (N = 8), 2,256 of 2,256 off-diagonal pairs were "equivalent" at almost every step. The selection was therefore again uninformative, and *nerode* and *random* again coincided. The outputs are kept outside the repository.

Equivalent pairs are now the **10% of pairs closest in behaviour**, measured by the maximum absolute difference in output probability over the 24 probe positions. The selection is then always a definite, behaviour-ranked set, matched in size by the random control. No verdict had been computed. The criteria are unchanged.
