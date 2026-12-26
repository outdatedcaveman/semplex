# Spike 193: Teacher-derived Nerode merging vs output distillation at low data

**Date:** 2026-12-07 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 187 (P318: merging pairs the *student itself* treats as equivalent beats merging random pairs by +0.11, but loses 0.065 to plain training, because a low-data net's own equivalences are noisy). **Front:** applications, F2 (training). **Gaps:** F2.

## Why this test

P318 says *which* states are merged matters, but the student's own equivalences are a poor target. The next question is whether good equivalences help.
- **Source of good equivalences:** a teacher that has learned the process (Spike 113's fully trained GRU).
- **The standard way to use a teacher:** output distillation (KD), i.e. matching its predictions on unlabelled strings.
- **The question:** does adding the teacher's *Nerode structure*, which hidden states should coincide, help beyond KD? This is relational distillation in the sense of Park et al. 2019, with the relation chosen by the theory as Myhill–Nerode equivalence.

## Design

- **Setting.** Spike 182's: 16 automata; N ∈ {8, 32} labelled strings (seed 18,200 + 10·id + N, i.e. Spike 182's seed 0); GRU-64 student; Adam 0.003 with cosine schedule; 1,500 full-batch steps.
- **Teacher.** Spike 113's `gru_a` for the automaton (exact to length 480, P308), frozen.
- **At each step,** 48 unlabelled strings of length 30 and a cut t ∈ [5, 29].
- **Arms.**
  - *kd:* label loss + 1.0 × BCE(student logits, teacher probabilities) on the unlabelled strings.
  - *kd_nerode:* kd + 0.5 × L_N. Here L_N pulls together the student's hidden states at t for pairs the **teacher** treats as equivalent: its output signs agree on all of 8 random suffixes × 6 letters. As in Spike 187, L_N is normalised by the mean over all pairs.
  - *kd_random:* kd + 0.5 × L_N on the same number of random pairs.
- **Score.** Held-out per-position accuracy on 300 fresh strings at T = 30 (T = 120 reported). λ values are fixed here, not tuned.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H193.1 | The teacher's Nerode structure helps beyond output distillation | mean(kd_nerode − kd) at T = 30 over the 32 runs ≥ +0.01 | ≤ 0 |
| H193.2 | …because of which states are merged | mean(kd_nerode − kd_random) ≥ +0.01 | ≤ 0 |

Anything else is *neither*.

## Commands

```
python -m experiments.spike193 run K/N
python -m experiments.spike193 analyse
```
