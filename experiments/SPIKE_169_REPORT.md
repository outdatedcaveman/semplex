# Spike 169: Is graded Myhill–Nerode geometry universal across learners? LSTM, tanh-RNN, and latent-prediction (NextLat) GRUs

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 167 (P294: in GRUs, semantic distance organises the geometry, 0.81 vs syntactic 0.19, with syntax inside each meaning), Spike 118 (P244: gated learners share a history trace, tanh-RNNs do not) and Spike 111 (P236: NextLat). **Gaps:** A12; the unification line. **Source prompt:** Liu et al., arXiv 2612.06223 (LeVJEPA: predicting in latent space rather than input space).

## Why this test

Three questions:
1. **Universality.** Is semantic geometry a property of gradient learners of sequences generally, or of the GRU?
2. **Gating.** The ungated tanh-RNN does not share the GRU's history trace (P244). Does it also lack the semantic metric?
3. **Latent prediction.** JEPA-style objectives predict *representations* of the future rather than surface tokens (LeVJEPA; NextLat, P236). The unification view suggests they should make representations *more purely semantic*: a smaller syntactic residue within each meaning.

## Design

- **Automata.** Spike 87's 16.
- **Learners**, per automaton:
  - `lstm` and `rnn`: `spike118.train(A, cell, seed = 16,900 + id)`, 6,000 steps, the Spike 118 recipe;
  - `nextlat`: `spike111.train_nextlat(A, seed = 16,950 + id)`, a GRU with the NextLat latent-prediction auxiliary loss.
  - The reference is the plain GRU from Spike 167 (P294, frozen).
- **Measures:** Spike 167's, unchanged, applied to each learner (seed 16,800 + id for the probe sequences):
  - ρ_sem (hidden distance vs 2^(−k));
  - ρ_syn (vs last-3-letter mismatch);
  - ρ_within (within one meaning, vs recency).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H169.1 | Semantic geometry is universal across gated and latent-prediction learners | ρ_sem > ρ_syn in ≥ 12/16 automata for **both** LSTM and NextLat | ≤ 8/16 for either |
| H169.2 | Gating carries the semantic metric | median ρ_sem(rnn) ≤ median ρ_sem(GRU, P294) − 0.10 | median ρ_sem(rnn) ≥ median ρ_sem(GRU) |
| H169.3 | Latent prediction purifies semantics | median ρ_within(nextlat) ≤ median ρ_within(GRU) − 0.10 | median ρ_within(nextlat) ≥ median ρ_within(GRU) |

Reference GRU medians from P294: ρ_sem 0.813, ρ_within 0.467. Anything else is *neither*.

## Commands

```
python -m experiments.spike169 run K/N
python -m experiments.spike169 analyse
```

## Results

(to be filled after the run)
