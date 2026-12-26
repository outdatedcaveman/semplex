# Spike 228: Is a transformer's dictionary a local smoother (total variation) rather than a path-norm circuit?

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 217 (P346): MLP completions follow exp(−β·path norm);
- Spikes 186 and 216 (P317, P347): transformers never extract as small automata.

**Theory:** `research/PATH_FORWARD_2026-12-11.md` §2, hypothesis T1, after Anato, Sakai & Imaizumi (arXiv 2612.17155): softmax attention implements a locally adaptive multiscale kernel smoother. **Gaps:** U1, F1.

## Design

- **Tasks.** The first 100 of Spike 139's 200 n = 4 tasks (12 seen inputs, 4 held out, 16 candidate completions each).
- **Transformers.** Each input is 4 bit tokens: a bit embedding plus a learned position embedding, d = 32. Two pre-norm layers, each with single-head self-attention and an MLP of width 64 (tanh), mean-pooled to a logit. Adam lr 3·10⁻³, 1,500 full-batch steps on the seen inputs, 5 seeds per task (torch seed 22_800), all models trained in one batch. Only fitted models are used.
- **MLP comparison.** Spike 139's nets on the same 100 tasks.
- **Costs per candidate completion g:**
  - PN(g), the tanh-dictionary path norm (Spike 217);
  - TV(g), the number of the 32 edges of the 4-cube whose endpoints g labels differently.
- **Law.** One-parameter exp(−β·cost), held-out log-likelihood per run with even/odd task splits (Spike 210 machinery).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H228.1 | Transformers follow total variation | ll(TV) − ll(PN) ≥ 0.10 nats/run on transformer completions | ll(PN) − ll(TV) ≥ 0.10 |
| H228.2 | Dissociation: MLPs follow the path norm on the same tasks | ll(PN) − ll(TV) ≥ 0.10 on MLP completions | ll(TV) ≥ ll(PN) |

Anything between the two bounds is NEITHER. If fewer than 50% of transformers fit, H228.1 is NO VERDICT.
