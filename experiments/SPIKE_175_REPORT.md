# Spike 175: Olmicro at two sizes, every layer, on automata that defeat recency

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 173 (P302: in context, Olmicro-275M codes unseen automata by recency at its middle layer, but the semantic margin tracks in-context competence, ρ 0.72; the last layer was Nerode-organised where inference was perfect). **Gaps:** A12, E3; the unification line. `trust_remote_code` approved by Bruno on 2026-12-06. The 810M repository's code was checked byte-identical to the 275M code reviewed in Spike 173.

## Why this test

P302 left three open points:
- the middle layer was fixed in advance, while the semantic cases appeared in the *last* layer;
- the model was the smallest one;
- several automata were easy for a recency heuristic, which lets a model score well without inferring the process.

This spike sweeps every layer, adds the 810M model, and uses the automata whose outputs are *least* predictable from the last three letters. There, competence requires tracking the hidden state.

## Design

- **Automata.** The 6 of Spike 87's 16 with the lowest last-3-letter output predictability (majority-rule accuracy, measured on random sequences before this registration):

  | id | predictability | states |
  |---|---|---|
  | 256 | 0.629 | 6 |
  | 205 | 0.664 | 5 |
  | 194 | 0.667 | 6 |
  | 359 | 0.710 | 8 |
  | 223 | 0.713 | 7 |
  | 344 | 0.719 | 9 |

- **Models.** `allenai/olmicro-275m-base` (10 layers) and `allenai/olmicro-810m-base` (15 layers), revision `main`, float32, CPU.
- **Prompts and measures.** Spike 173's, unchanged: 16 sequences × 80 steps, positions 20–79, in-context accuracy, and ρ_sem / ρ_syn. They are now computed at **every** layer.
- **Per cell (model × automaton):**
  - the best-layer semantic margin M = max over layers of (ρ_sem − ρ_syn);
  - the number of layers with ρ_sem > ρ_syn.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H175.1 | The larger LM builds semantic geometry in some layer | 810M: M > 0 in ≥ 3 of 6 automata | M ≤ 0 in all 6 |
| H175.2 | Scale makes in-context geometry more semantic | M(810M) > M(275M) in ≥ 4 of 6 | in ≤ 2 of 6 |
| H175.3 | Semantic geometry tracks competence where recency fails | Spearman over the 12 cells between M and in-context accuracy ≥ 0.5 | ≤ 0 |

Anything else is *neither*.

## Commands

```
python -m experiments.spike175 run
python -m experiments.spike175 analyse
```

## Results

(to be filled after the run)
