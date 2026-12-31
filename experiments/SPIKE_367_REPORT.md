# Spike 367: does the unified selection law predict what noisy-label nets do?

**Date:** 2026-12-31 · **Status:** answered (HELD ×2, NEITHER ×1) · **Follows:** Spikes 46 (P157–P159) and 352/353 (P536/P537).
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

Run on 2026-12-31 from the pre-registration commit (e6141cf). Results: `experiments/results/spike367.json`; nets in `experiments/results/spike367_raw/`. Every noisy-label net fits its noisy seen labels (fit fraction 1.0, 2000 runs per k).

The clean-law parameters, fitted once on Spike 139's clean completions: T = 1.34, β = 0.94, κ = −0.10, θ_nv = 2.94.

**Per-cell agreement with the nets' held-out labels:**

| k flipped | law (clean, no refit) | circuit | kernel |
|---|---|---|---|
| 0 (descriptive; Spike 139's nets) | 0.799 | 0.726 | 0.702 |
| 1 | **0.825** | 0.763 | 0.737 |
| 2 | **0.835** | 0.773 | 0.739 |

**Transfer, in nats per run:**

| k | clean-law plug-in | refit held-out | gap |
|---|---|---|---|
| 1 | −1.432 | −1.423 | 0.009 |
| 2 | −1.457 | −1.456 | 0.0006 |

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H367.1 | NEITHER | law agreement 0.825 (k = 1), 0.835 (k = 2) | held ≥ 0.85 at both; broken < 0.75 |
| H367.2 | **HELD** | law − max(circuit, kernel) = +0.062 (k = 1), +0.062 (k = 2) | ≥ 0.03 at both |
| H367.3 | **HELD** | gap 0.009 and 0.0006 | ≤ 0.10 at both |

**Post-hoc ceiling (not a verdict).** The nets' own per-cell majority agrees with individual nets 0.909 (k = 1) and 0.914 (k = 2). No deterministic per-task predictor can exceed it. The law captures (0.83 − 0.5)/(0.91 − 0.5) ≈ 80 % of the attainable agreement above chance.

## What this means

- **The unified law is noise-proof.** Fitted on clean tasks and never refitted, it predicts the completions of nets trained on corrupted labels as well as a law refitted on the noisy data itself (gaps ≤ 0.01 nats per run).
  - Label noise does not change what nets prefer. It only changes which completions are admissible.
  - That is the account A8 asked for: what noisy-label nets do on held-out inputs is the same selection law applied to the noisy constraints.
- **It beats the circuit and kernel predictors by about 6 points,** at every noise level, including k = 0.
- **A8's closure bar (0.85) is not reached.** The law reaches 0.83, about 80 % of the way from chance to the 0.91 ceiling set by the nets' own seed-to-seed variability. A predictor-based closure of A8 at n = 4 needs either a sharper law or a lower bar, matched to the seed ceiling.
- **Comparison with Spike 46.** That was n = 6 with 48 seen cells, where the best circuit and the kernel each reached about 0.75. The settings differ, so the numbers are not directly comparable.
- **Limitations.**
  - n = 4, one recipe, k ≤ 2 of 12 seen labels (17 %).
  - The law is evaluated by its per-cell modal prediction.
