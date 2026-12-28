# Spike 337: does the razor-tail theorem predict Bayesian generalisation on real data with noise features?

**Date:** 2026-12-28 · **Status:** pre-registered · **Follows:** Spike 336 (Theorem 17); the "real-world consequence" step of the publication plan.

## Question

Theorem 17 concerns exact Boolean computation. Its mechanism is general: for a scale-invariant model only the direction of θ matters, and the prior acts through its angular projection.
- An i.i.d. heavy-tailed prior (Cauchy) projects onto sparse directions, along a few axes.
- A Gaussian prior projects onto the uniform distribution on the sphere.
- A bounded cube prior projects onto dense directions (its angular density is ∝ ‖ω‖_∞^{−d}, peaked at the cube's diagonals).

So with many irrelevant features, a Bayesian perceptron should be hurt most by the cube prior and least by the Cauchy prior. This transfers the theorem heuristically to real data; it is not implied by it.

## Design

- Data: sklearn breast-cancer (569 × 30, bundled; standardised), plus an intercept and u pure-noise N(0, 1) features, u ∈ {0, 30, 100, 300}.
- 6 random splits, each with 60 training and 509 test points. The split and noise seeds are fixed per split and shared across priors.
- Model: a perceptron with a scale-invariant likelihood (label correct with probability 0.9 if y·(x·θ) > 0, otherwise 0.1).
- Priors: i.i.d. uniform[−1, 1], N(0, 1), Cauchy on every coordinate.
- Posterior: exact coordinate-wise Gibbs, 700 sweeps with burn-in 200 and thinning 5 (100 kept). Prediction is the posterior majority vote.
- *Check before registration* (`check`): on a 2-d toy posterior the sampler's P(θ₁ > 0) matches numerical integration (uniform 0.2691 vs 0.2689; Gaussian 0.2465 vs 0.2443; Cauchy 0.2650 vs 0.2624, at 2·10⁵ sweeps). One u = 300 chain of 50 sweeps takes 1.5 s.

## Hypotheses and kill criteria (u = 300 unless stated)

| ID | Hypothesis | Held if | Broken otherwise |
|---|---|---|---|
| H337.1 | accuracy ordering Cauchy > Gaussian > cube | mean paired differences (Cauchy − Gauss) > 0 and (Gauss − cube) > 0 | |
| H337.2 | degradation ordering | mean drop acc(u=0) − acc(u=300): cube > Gauss > Cauchy | |
| H337.3 | mechanism: share of ‖θ‖² on noise features | posterior mean share: cube > Gauss > Cauchy | |
