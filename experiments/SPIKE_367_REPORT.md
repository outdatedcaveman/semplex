# Spike 367: does the unified selection law predict what noisy-label nets do?

**Date:** 2026-12-31 · **Status:** pre-registered · **Follows:** Spikes 46 (P157–P159) and 352/353 (P536/P537).
- **Front switch (AGENTS rule 6).** Spikes 363–366 studied training dynamics; this one returns to gap A8, label noise.
- **A8.** Spike 46 found that noisy-label nets agree with their best circuit only 0.75 of the time, about as often as with the kernel. A8 closes, by its pre-registered condition, when "a predictor agrees with noisy-label nets ≥ 0.85".
- **The candidate.** The unified law P537: trained ∝ P_prior^T · exp(−βC − κK − θ·nv), fitted on clean tasks. It is used here without refitting.

**Prior art (AGENTS rule 9).** Label-noise memorisation by overparameterised nets is classic (Zhang et al. 2017). Mingard et al. 2025 use label corruption on MNIST to vary target complexity. Neither predicts held-out completions of noisy-label nets on an exact atlas. No novelty claim beyond that.

## Design

- **Tasks.** Spike 139's 200 tasks (n = 4; 12 seen and 4 held cells; cost-3 and cost-4 targets).
- **Noise.** With seed 36700, draw a random order of each task's seen cells. Flip the first k labels, for k = 1 and k = 2 (nested).
- **Nets.** Spike 139's recipe exactly (`S36.train`: tanh, width 8, Adam lr 0.03, wd 0.03, output scale 0.5, 3000 steps), 10 seeds per task, seed 36710 + k. Only nets that fit their (noisy) seen labels count.
- **Completions.** For each noisy task, the 16 functions agreeing with the noisy seen labels, with:
  - C, the atlas threshold-circuit cost;
  - K, disagreement with the kernel completion of the noisy labels (Spike 210's kernel);
  - nv, the number of essential variables;
  - log P_prior, from Spike 352's width-8 prior with add-one smoothing.
- **Predictors** of each held cell's label:
  - **Law:** the clean TV law with θ fitted once on Spike 139's clean completions (`spike354.rows_for(8)`), never refitted. Predict 1 where the law's marginal P(cell = 1) > 0.5.
  - **Circuit:** the per-cell majority over the minimum-cost completions; ties go to the kernel.
  - **Kernel:** the kernel completion.
- **Agreement.** Per fitted net run, the fraction of its 4 held cells on which the predictor matches the net; averaged over runs, per k.
- **Transfer.**
  - Plug-in log-likelihood per net run of the noisy completions under the clean law.
  - Against it, the held-out (even/odd folds) log-likelihood of the TV law refitted on the noisy rows.
  - gap = refit − clean-law plug-in.
- **Descriptive.** The same agreements at k = 0, on Spike 139's own nets.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H367.1 | The clean law predicts noisy-label nets (A8's closure bar) | law agreement ≥ 0.85 at both k = 1 and k = 2 | < 0.75 at either k |
| H367.2 | The law beats the circuit and kernel predictors | law − max(circuit, kernel) ≥ 0.03 at both k | ≤ 0 at either k |
| H367.3 | The law transfers to noisy data without refitting | gap ≤ 0.10 nats/run at both k | gap > 0.30 at either k |

Outcomes between the bounds are NEITHER.

## Results

(to be filled after the run)
