# Spike 230: What is the transformer's selection energy? Multiscale smoothing against permutation symmetry

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any analysis) · **Follows:** Spike 228 (P357): transformers follow cube total variation rather than the path norm. Their law is weak, though: 1.05 nats/run above uniform, against 1.77 for MLPs under the path norm.

**Theory:** U1 says one law form with the architecture's own energy. Spike 228 found the transformer's energy only partly. Two candidates complete it:
- **(a) Multiscale smoothing.** Anato et al. (2612.17155) describe attention as a locally adaptive *multiscale* kernel smoother, so label changes at Hamming distance 2–4 may matter, not only at distance 1.
- **(b) Permutation symmetry.** Bit tokens are mean-pooled, so with weak position embeddings a transformer is close to a set function. It would then prefer completions that depend only on Hamming weight (the Deep Sets dictionary).

**Gaps:** U1, F1.

## Data

This is a reanalysis only: no new training. The transformer completions are Spike 228's (`spike228_raw/tf_nets.json`: 100 tasks × 5 seeds, all fitted). The MLP completions are Spike 139's nets on the same 100 tasks, via Spike 210's rows.

## Costs per candidate completion g (16 per task)

- **TV_r**, r = 1..4: the number of input pairs at Hamming distance r that g labels differently. TV_1 is Spike 228's TV.
- **SYM**: Σ_w min(#ones, #zeros) of g within each Hamming-weight class w = 0..4. It is 0 exactly when g is a symmetric function.
- **PN**: the tanh path norm (Spike 217).

## Laws

Each law is log-linear with held-out log-likelihood per run, from Spike 210's even/odd task split.

| Law | Features |
|---|---|
| L_TV | TV_1 |
| L_MS | TV_1, TV_2, TV_3, TV_4 |
| L_SYM | SYM, TV_1 |
| L_ALL | SYM, TV_1..TV_4, PN |
| L_PN | PN |
| L_PNSYM | PN, SYM (MLPs) |
| L_0 | uniform |

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H230.1 | Multiscale smoothing adds to TV for transformers | ll(L_MS) − ll(L_TV) ≥ 0.10 | < 0.03 |
| H230.2 | Permutation symmetry adds to TV for transformers | ll(L_SYM) − ll(L_TV) ≥ 0.10 | < 0.03 |
| H230.3 | The symmetry bias is the transformer's, not the MLP's | MLP: ll(L_PNSYM) − ll(L_PN) < 0.05 | ≥ 0.10 |
| H230.4 | With its own energy, the transformer law is as sharp as the MLP's | ll(L_ALL) − ll(L_0) ≥ 1.5 for transformers | < 1.2 |

Anything between the bounds is NEITHER.
