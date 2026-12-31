# Spike 366: where does GD's stronger razor come from: a head start or a faster rate?

**Date:** 2026-12-31 · **Status:** answered (HELD ×2, NEITHER ×2) · **Follows:** Spike 365 (P553) and Spike 357 (P543).
- P543: under the TV law (P537), the extra essential-variable weight θ_nv is 2.57 after 3000 GD steps against 2.17 after 3000 Adam steps.
- P553: yet Adam shrinks unsupported weight share faster (γ 0.163 vs 0.089), and late drop rates are equal.
- So either GD's razor advantage is already set when the nets fit (a head start), or it accumulates at a faster post-fit rate.

**Data: no new training.** This is an analysis of the frozen trajectories of Spike 365 (`experiments/results/spike365_raw/*.npz`): 200 tasks × 40 seeds, functions at steps 100 … 25600, for GD, Adam and AdamW. The script is new; Spike 365's files are only read.

**Prior art (AGENTS rule 9).** Mingard et al. 2025 treat optimizer effects as "2nd-order" deviations from P_B ≈ P_SGD. This spike measures one of them. It claims no mechanism.

## Design

- **θ_nv(t).** At each checkpoint and for each optimizer, fit the TV law (log P_prior, −C, −K, −nv; Spike 352's width-8 prior and rows, `experiments.spike354.rows_for(8)` and `groups(·, "TV")`, exactly as in Spike 357) to the fitted nets' completions. Read θ_nv(t), the coefficient on −nv.
- **Gap.** gap(t) = θ_GD(t) − θ_Adam(t).
- **Log-time fits.** θ(t) = a + b·log t by least squares over the 7 checkpoints 400 … 25600, per optimizer.
- **Gate.** At every checkpoint used, ≥ 90 % of nets must be fitted (Spike 365: ≥ 99.8 % by step 25600).

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H366.1 | P543's ordering replicates on new seeds and longer training | gap(25600) ≥ 0.2 | gap(25600) ≤ 0 |
| H366.2 | The razor grows linearly in log t | GD and Adam both: b > 0 and R² ≥ 0.8 | b ≤ 0 for GD or for Adam |
| H366.3 | GD's advantage is a head start set by step 400, not a faster rate | gap(400) ≥ 0.75·gap(25600) | gap(400) ≤ 0.25·gap(25600) |
| H366.4 | Weight decay steepens the razor's growth, as it steepens share decay (P553) | b_AdamW ≥ b_Adam + 0.05 | b_AdamW ≤ b_Adam |

Outcomes between the bounds are NEITHER. H366.3 is evaluated only if H366.1 holds; otherwise it is NEITHER.

## Results

Run on 2026-12-31 from the pre-registration commit (d4e6f83). Results: `experiments/results/spike366.json`. The gate is met at every checkpoint (≥ 99.8 % fitted).

**θ_nv(t), the extra essential-variable weight beyond the tempered prior:**

| step | GD | Adam | AdamW |
|---|---|---|---|
| 400 | 2.33 | 2.09 | 2.14 |
| 800 | 2.54 | 2.23 | 2.21 |
| 1600 | 2.65 | 2.23 | 2.37 |
| 3200 | 2.80 | 2.26 | 2.45 |
| 6400 | 2.79 | 2.32 | 2.62 |
| 12800 | 2.84 | 2.39 | 2.75 |
| 25600 | 2.83 | 2.24 | 2.81 |

Log-time slopes b, from θ = a + b·log t over steps 400–25600:
- GD 0.117 (R² 0.83);
- Adam 0.045 (R² 0.53);
- AdamW 0.171 (R² 0.99).

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H366.1 | **HELD** | gap(25600) = 0.593 | ≥ 0.2 |
| H366.2 | NEITHER | GD b 0.117, R² 0.83; Adam b 0.045, R² 0.53 | held: both b > 0 and R² ≥ 0.8 |
| H366.3 | NEITHER | gap(400) = 0.239 = 0.40 × gap(25600) | held ≥ 0.75×; broken ≤ 0.25× |
| H366.4 | **HELD** | b_AdamW − b_Adam = +0.126 | ≥ 0.05 |

## What this means

- **GD's stronger razor replicates (P543), with 40 seeds and 8× longer training.** At step 25600 the gap is 0.59 nats per essential variable.
- **It is part head start, part rate.** 40 % of the final gap is already there at step 400. After that, GD's razor keeps growing at about 0.12 per unit log t, while Adam's levels off near 2.2–2.4 within noise.
- **Share decay does not translate into razor under Adam.** Adam shrinks unsupported weight share fastest among the wd-free optimizers (P553), yet its razor stops growing. AdamW's razor grows fastest and most cleanly (R² 0.99), matching its fastest share decay.
  - So under GD and AdamW, razor growth tracks share decay. Under Adam it decouples.
  - A candidate reason is Adam's per-coordinate normalization. It shrinks unsupported weights relative to the others in parameter space, but along directions that do not move unseen cells across the sign threshold. This is a hypothesis for the next spike, not a finding.
- **Toward θ_nv(t).** Under GD, θ_nv(t) ≈ 1.6 + 0.117·log t over steps 400–25600 is a usable empirical law. Combined with share ∝ t^(−0.089), it gives Δθ/Δ(−log share) ≈ 1.3 nats per nat of share lost. This is a phenomenological link, not a derivation.
- **Limitations.**
  - One task family, n = 4, one learning rate per optimizer.
  - θ_nv is a fitted coefficient (TV law), with correlated parameters T, β and κ.
  - The Adam plateau could be a fluctuation: its last point drops from 2.39 to 2.24.
