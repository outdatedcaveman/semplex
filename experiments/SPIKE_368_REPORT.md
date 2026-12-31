# Spike 368: why Adam's shrinking weight share does not strengthen its razor

**Date:** 2026-12-31 · **Status:** pre-registered · **Follows:** Spikes 365 (P553) and 366 (P554).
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

(to be filled after the run)
