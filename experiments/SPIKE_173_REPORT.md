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

`experiments/results/spike173.json`; raw outputs in `spike173_raw/` (40 cells: 8 automata × 5 revisions).

Medians over the 8 automata, middle layer:

| revision | ρ_sem > ρ_syn | median ρ_sem | median ρ_syn | median in-context accuracy |
|---|---|---|---|---|
| initialisation | 0/8 | 0.099 | 0.482 | 0.457 |
| step 2,000 | 0/8 | 0.119 | 0.512 | 0.717 |
| step 10,000 | 0/8 | 0.123 | 0.490 | 0.780 |
| end of stage 1 | 0/8 | 0.140 | 0.417 | 0.824 |
| final (`main`) | **0/8** | 0.154 | 0.398 | 0.836 |

Spearman over the 40 cells, between the semantic margin (ρ_sem − ρ_syn) and in-context accuracy: **0.725**.

**Exploratory (not pre-registered), last layer at `main`.** Where in-context prediction is perfect or near-perfect, the last layer *is* semantic:
- automaton 205: accuracy 1.00, ρ_sem 0.81 vs ρ_syn 0.28;
- automaton 254: accuracy 0.945, ρ_sem 0.51 vs ρ_syn 0.45.

Everywhere else the last layer is syntactic (ρ_sem 0.07–0.18 vs ρ_syn 0.43–0.46).

### Verdicts

- **H173.1 BROKEN.** At the final checkpoint the middle layer is semantic in 0 of 8 automata (broken ≤ 2).
- **H173.2 NEITHER.** Initialisation is syntactic (0/8), as predicted, but so is the final model at this layer.
- **H173.3 HELD.** The semantic margin tracks in-context competence across automata and checkpoints (ρ = 0.725, bar 0.5).

### What this means

- **A pretrained LM inferring an unseen process in context does not, in general, organise its states by meaning.** Its default code for these letter/output streams is surface recency. Pretraining slowly shifts the balance toward semantics: median ρ_sem rises from 0.10 to 0.15 and ρ_syn falls from 0.48 to 0.40, alongside in-context accuracy rising from 0.46 to 0.84. But it never crosses over at the middle layer.
- **Semantic geometry is the signature of competence.** Across automata and checkpoints, the more semantic the geometry, the better the model infers the process (ρ 0.72). Where it infers the process perfectly, the last layer is organised by Nerode distance just as the trained GRUs are (0.81 vs 0.28). Much of the 0.84 median accuracy is plausibly achieved by recency heuristics; for most of these automata the output is largely predictable from the last letters.
- **For the unification thesis** this sharpens the claim. A sequence model's representation becomes semantic *to the extent that it has grasped the process*. Meaning-organised geometry and genuine inference go together, and surface organisation is what remains when inference is partial. This holds both for learners trained on the process (P294–P301) and, here, for a general LM in context.
- **Limits.**
  - One small model (275M) on CPU, 8 automata, 16 prompts each.
  - Middle layer fixed in advance.
  - Recurrent-dominant hybrid architecture.
  - The last-layer semantic cases are two automata, and exploratory.
