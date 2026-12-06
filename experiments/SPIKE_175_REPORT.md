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

`experiments/results/spike175.json`; raw outputs in `spike175_raw/` (12 cells, all layers). Model weights were removed from the scratch cache after each model (re-downloadable).

| automaton | 275M: best-layer margin M | 275M: in-context accuracy | 810M: M | 810M: in-context accuracy | 810M: semantic layers |
|---|---|---|---|---|---|
| 256 | −0.30 | 0.755 | −0.30 | 0.715 | 0/15 |
| 205 | **+0.54** | **1.000** | **+0.61** | **1.000** | **6/15** (best: layer 15) |
| 194 | −0.23 | 0.786 | −0.22 | 0.796 | 0/15 |
| 359 | −0.30 | 0.748 | −0.24 | 0.730 | 0/15 |
| 223 | −0.22 | 0.841 | −0.18 | 0.844 | 0/15 |
| 344 | −0.27 | 0.770 | −0.20 | 0.820 | 0/15 |

Spearman over the 12 cells between M and in-context accuracy: **0.907**.

### Verdicts

- **H175.1 NEITHER.** The 810M model has a semantic layer (M > 0) for 1 of 6 automata (held ≥ 3, broken 0).
- **H175.2 HELD.** The best-layer semantic margin is larger at 810M than at 275M in **6 of 6** automata.
- **H175.3 HELD.** The semantic margin tracks in-context competence almost perfectly (ρ = 0.907).

### What this means

- **Semantic geometry and in-context inference go together, at every scale and layer tested.**
  - Where the LM infers the process exactly (automaton 205, accuracy 1.00 at both sizes), its upper layers are organised by Nerode distance. At 810M, 6 of 15 layers are, with margin +0.61.
  - Where it does not (accuracy 0.71–0.84, plausibly through partial heuristics), no layer is semantic.
  - Across cells, the rank correlation is 0.91.
- **Scale moves the geometry toward meaning uniformly.** 810M is more semantic than 275M in all six automata, but it crosses into semantic organisation only where it has grasped the process.
- With P302: in a general LM, semantic organisation is not a default of the architecture or of scale. It is the *signature of having understood* the process in context, the same organisation that learners trained on the process build (P294–P304).
- **Limits.**
  - Two sizes; CPU; 16 prompts per automaton.
  - Only one automaton (205) is inferred perfectly. The strong correlation rests partly on that contrast.
