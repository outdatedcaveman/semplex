# Spike 247: Weight tying on the n = 4 tasks, where transformers fit (the Karpathy-100K mechanism, fourth attempt)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spikes 236, 237 and 242 (P366, P367, P372): the sequence version is untestable because small causal transformers do not fit.
- Spike 228 (P357): untied transformers fit the n = 4 tasks (100%) and select by total variation.

**Prediction (margin-flow theory, prediction 3):** tying weights makes iterated computations cheap, which moves the energy from smoothing (TV) towards circuit cost (PN). Tying also shares one block across depth, so its selection should be sharper.

## Design

- **LOOP arm:** Spike 228's transformer with its two untied layers replaced by one block applied 4 times with tied weights. Same tasks (the first 100 of Spike 139), 5 seeds, Adam 3·10⁻³, 1,500 steps, torch seed 24_700.
- **STD arm:** Spike 228's existing untied completions.
- **Measures:**
  - Δ = ll(L_PN) − ll(L_TV) per arm (Spike 210 held-out split);
  - seed agreement: the probability that two fitted seeds of a task pick the same completion.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H247.1 | Tying moves the energy towards circuit cost | Δ_LOOP − Δ_STD ≥ 0.10 | ≤ 0 |
| H247.2 | Tying sharpens selection | agreement(LOOP) − agreement(STD) ≥ 0.05 | ≤ 0 |

Anything between the bounds is NEITHER.

**Guard:** if the LOOP arm fits fewer than 50% of runs, every verdict is NO VERDICT.

**Caveat stated in advance:** LOOP has fewer parameters than STD.
