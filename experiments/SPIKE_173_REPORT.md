# Spike 173: Does a real language model build graded Myhill–Nerode geometry in context? Olmicro-275M over pretraining

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 167–171 (P294–P300: gated recurrent learners trained on automata embed the shortest-separation Nerode metric; learners align from it without pairs). **Gaps:** A12, E3; the unification line. **Sources:** Ai2 Olmicro (open hybrid Gated-DeltaNet/attention LM with 213 checkpoint branches); Kim, "Plato's Key Over Training". Running the model's published code (`trust_remote_code`) was approved by Bruno on 2026-12-06. The code was read before use: it imports only torch and transformers; `fla` and `kernels` are absent, so the pure-torch path runs.

## Why this test

Our learners were *trained* on the automata. A pretrained language model has never seen these automata. If it nevertheless organises its hidden states *in context* by the semantic (Nerode) distance between the generating automaton's states, rather than by surface recency, the graded Myhill–Nerode geometry is not an artefact of task training. It would be a general way gradient-trained sequence models represent a process they are inferring.

Olmicro is 80% recurrent (Gated DeltaNet, a gated linear recurrence). P298 predicts gating supports semantic geometry. Its pretraining checkpoints let us ask *when* such geometry appears.

## Design

- **Model.** `allenai/olmicro-275m-base` (10 layers, hidden size 640), float32 on CPU, at five revisions:
  - `stage1-step0000000` (initialisation);
  - `stage1-step0002000`;
  - `stage1-step0010000`;
  - `stage1-step0161186` (end of stage 1);
  - `main` (final).
- **Automata.** The 8 smallest of Spike 87's 16 (4–6 states): ids 20, 95, 254, 74, 205, 194, 233, 256. Letters (including the stay letter) map to the single tokens " a", " b", " c", " d"; outputs map to " x" (0) and " y" (1).
- **Prompts.** 16 sequences per automaton (seed 17,300 + id) of 80 steps, written as `letter output letter output …` (160 tokens) from the start state.
- **Hidden states.** At each *letter* token of steps 20–79, where the next token is that state's output: 60 positions × 16 sequences. Layer: the middle layer (`hidden_states[5]`) is primary; the last layer is reported.
- **Measures**, per automaton and revision (Spike 167's, on these positions):
  - ρ_sem (hidden distance vs 2^(−k), Nerode depth);
  - ρ_syn (vs mismatches among the last 3 letters);
  - ρ_within;
  - in-context accuracy: the share of output positions where the model gives the correct output token a higher logit than the wrong one.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H173.1 | The final LM organises in-context states semantically | at `main`, ρ_sem > ρ_syn (middle layer) in ≥ 5 of 8 automata | in ≤ 2 of 8 |
| H173.2 | Semantic geometry is learned in pretraining, not given by the architecture | at initialisation ρ_sem > ρ_syn in ≤ 2 of 8 automata, and at `main` in at least 3 more automata than at initialisation | at initialisation in ≥ 5 of 8 |
| H173.3 | Semantic geometry tracks in-context competence | Spearman, over all 40 (automaton × revision) cells, between (ρ_sem − ρ_syn) and in-context accuracy ≥ 0.5 | ≤ 0 |

Anything else is *neither*.

**Pre-stated reading.**
- **H173.1–2 held:** a real pretrained LM, inferring an unseen process in context, places its states by meaning: by how soon they can be told apart. The graded Myhill–Nerode geometry is a general property of trained sequence models, and it emerges during pretraining.
- **H173.1 broken:** in context, the LM represents these streams mainly by surface recency. Semantic geometry would then be specific to models trained on the process itself.

## Commands

```
python -m experiments.spike173 run
python -m experiments.spike173 analyse
```

## Results

(to be filled after the run)
