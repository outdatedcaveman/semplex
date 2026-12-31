# Spike 368: why Adam's shrinking weight share does not strengthen its razor

**Date:** 2026-12-31 · **Status:** answered (HELD ×1, BROKEN ×2) · **Follows:** Spikes 365 (P553) and 366 (P554).
- Adam's unsupported path-norm share falls fastest of the two optimizers without weight decay (γ 0.163 vs GD's 0.089), yet its razor θ_nv levels off. Known slopes of θ_nv per unit log t: AdamW 0.171, GD 0.117, Adam 0.045.

**Candidate explanation.** Path-norm share counts weights, not their effect on the output. In tanh units, supported weights can keep growing after the unit has saturated. That lowers everyone else's *share* without changing the function. If so, Adam's falling share is mostly growth of the supported weights, and the *functional* influence of unsupported inputs does not fall.

**Prior art (AGENTS rule 9).** The shared mind and library were unreachable for this round (PC off), and no external search was run. No novelty is claimed.

## Design

- **Training.** Spike 365's runs repeated exactly (seed 36500, 200 tasks × 40 seeds, GD / Adam / AdamW, steps 100 … 25600), now recording functional quantities. Validity gate: the functions at every checkpoint must equal Spike 365's for ≥ 99.9 % of (net, checkpoint) pairs.
- **Cohort.** As in Spike 365: nets fitted at step 400 and at all later checkpoints, with at least one input inert at step 400.
- **Functional influence.** I_i = mean over all 16 inputs x of |z(x) − z(x ⊕ i)|, with z the logit. Functional share = I_i / Σ_j I_j. γ_F is minus the slope of the mean log functional share of the unsupported inputs on log t, steps 400 … 25600.
- **Absolute path norm.** A = change from step 400 to 25600 in the mean log of s_i = Σ_h |W2_h||W1_hi| (not divided by the total) for the unsupported inputs.
- **Descriptive.** Mean unit saturation (mean tanh² over units and inputs), total path norm, and the ratio of unsupported influence to the smallest unseen |z|.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H368.1 | Measured by function, Adam does not shrink unsupported inputs faster than GD | γ_F(Adam) ≤ γ_F(GD) − 0.02 | γ_F(Adam) ≥ γ_F(GD) + 0.02 |
| H368.2 | Adam's falling share is growth of the other weights | A(Adam) ≥ 0 | A(Adam) ≤ −0.3 |
| H368.3 | Functional decay orders the optimizers as their razor growth does | γ_F(AdamW) > γ_F(GD) > γ_F(Adam) | Adam does not have the smallest γ_F |

Outcomes between the bounds are NEITHER. If the validity gate fails, all are NEITHER.

## Results

Run on 2026-12-31 from the pre-registration commit (d46815a). Results: `experiments/results/spike368.json`. Validity gate met: the functions equal Spike 365's in 100 % of cases.

| optimizer | γ path-norm share | γ_F functional share (95 % bootstrap) | absolute unsupported path norm, log change | saturation, step 400 → 25600 |
|---|---|---|---|---|
| GD | 0.089 | 0.092 (0.087–0.097) | +0.23 | 0.63 → 0.71 |
| Adam | 0.163 | 0.195 (0.182–0.208) | +0.59 | 0.74 → 0.84 |
| AdamW | 0.281 | 0.328 (0.310–0.348) | −0.13 | 0.74 → 0.79 |

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H368.1 | **BROKEN** | γ_F(Adam) − γ_F(GD) = +0.102 | broken ≥ +0.02 |
| H368.2 | **HELD** | +0.59 | ≥ 0 |
| H368.3 | **BROKEN** | order AdamW > Adam > GD | broken: Adam not smallest |

## What this means

- **The proposed explanation is refuted.** Unsupported inputs lose influence on the output under Adam too, and about twice as fast as under GD. The falling share is not an artefact of counting weights.
- The bookkeeping half was right: Adam's unsupported weights grow in absolute size; their share falls because the rest grow faster. That does not explain the razor.
- Unsupported influence relative to the smallest unseen |z| (descriptive) also falls faster under Adam. So three different measures of "unsupported inputs matter less" rank Adam above GD, while θ_nv ranks it below.
- **Consequence for P554.** "Razor growth tracks share decay under GD and AdamW" rests on two optimizers and fails on the third by every measure tried. Share decay should not be treated as the driver of θ_nv.
- These measures follow inputs that are *already* unused at step 400. θ_nv is about which functions nets hold in total. The two need not move together, and that mismatch may be the whole puzzle. Not tested.
