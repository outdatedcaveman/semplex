# Spike 364: is unsupported weight share a power law in training time, and how do the optimizers differ?

**Date:** 2026-12-30 · **Status:** answered (NEITHER ×4: the gate failed) · **Follows:** Spike 363 (P550).
- Post-fit variable drops are threshold crossings of a relative decay of unsupported path-norm share, about −0.08 to −0.10 nats per doubling of steps.
- That suggests the candidate law share ∝ t^(−γ) with γ ≈ 0.13.
- Spike 357 (P543) found plain GD gives a stronger post-fit razor than Adam.
- This is gap U1's next action.

**Prior art (AGENTS rule 9).**
- Under GD with cross-entropy on separable data, parameters grow like log t while their direction converges to max-margin only at a rate of order 1/log t (Soudry et al. 2018). Slow, log-type convergence is therefore expected.
- Adam's implicit bias differs from GD's (an ℓ∞-type margin rather than ℓ2, in the literature on adaptive methods; not re-read here).
- We do not claim the mechanism. We test a quantitative law and an optimizer ordering on the exact atlas.

## Design

- **Recipe.** Spike 139's family: tanh, width 8, n = 4, out scale 0.5, Spike 139's 200 tasks × 10 seeds. New seed 36400.
- **Three optimizers:**
  - plain full-batch GD, lr 1.0, no weight decay;
  - Adam, lr 0.03, no weight decay;
  - AdamW, lr 0.03, decoupled weight decay 0.003.
- **Checkpoints.** Steps 100, 200, 400, …, 25600 (doubling). At each, record the function, whether it fits, W1 and W2.
- **Unsupported inputs.** For each net fitted at step 400 and at every later checkpoint, the inputs that are inert (not in the ANF) at step 400. These form a fixed set per net.
  - Share is s_i / Σ_j s_j with s_i = Σ_h |W2_h||W1_{h,i}| (as in Spike 363).
  - L(t) = mean over these nets and inputs of log share.
- **Fit.** L(t) = a − γ·log t by least squares over the 7 checkpoints 400 … 25600, separately per optimizer. R² is reported.
- **Drop curve.** Among GD nets fitted at every checkpoint from 400 on, D(t) is the fraction whose essential-variable count is below their count at step 400.
- **Gate.** Each optimizer needs ≥ 300 qualifying nets with at least one inert input. Otherwise its hypotheses are NEITHER. A γ fit with R² < 0.9 makes the hypotheses that use it NEITHER.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H364.1 | Spike 363's law transfers to new seeds and 2.5× longer training under GD | γ_GD ∈ [0.08, 0.20] | γ_GD < 0.04 or > 0.30 |
| H364.2 | Adam shrinks unsupported share more slowly than GD | γ_Adam ≤ γ_GD − 0.03 | γ_Adam ≥ γ_GD |
| H364.3 | Weight decay speeds it up | γ_AdamW ≥ γ_Adam + 0.05 | γ_AdamW ≤ γ_Adam |
| H364.4 | Drops accumulate logarithmically under GD | linear fit of D(t) on log t over 400 … 25600: slope > 0 and R² ≥ 0.8 | slope ≤ 0 |

Outcomes between the bounds are NEITHER.

## Results

Run on 2026-12-30 from the pre-registration commit (66c11f6). Results: `experiments/results/spike364.json`; raw trajectories in `experiments/results/spike364_raw/`. All three optimizers fit 99.95–100 % of nets.

**Gate failed.** Only 134 (GD), 138 (Adam) and 138 (AdamW) nets have an input that is inert at step 400 and stay fitted from step 400 on, against the bar of ≥ 300. Most Spike 139 completions use all four variables. **All four hypotheses are therefore NEITHER by the pre-registered rule.** This was a design oversight: the cohort size was not checked before registration.

**Descriptive only** (below the gate, not verdicts):

| optimizer | γ (fit of mean log share on log t, steps 400–25600) | R² | drop fraction at 25600 (cohort from step 400) |
|---|---|---|---|
| GD | 0.090 | 0.992 | 0.95 % |
| Adam | 0.169 | 0.997 | 0.90 % |
| AdamW (wd 0.003) | 0.300 | 0.984 | 1.45 % |

- In every optimizer, unsupported share decays as a clean power of t (R² ≥ 0.98).
- GD's exponent (0.09) is just inside H364.1's band.
- Adam's is larger than GD's, the opposite of H364.2's prediction. Weight decay adds about 0.13.
- Almost no drops happen after step 400: most occur by step 200 (Spike 363), so D(t) is nearly flat in this cohort.

**Follow-up.** Spike 365 reruns the same design with four times the nets (40 seeds per task) and the hypotheses unchanged, so the gate can be met.
