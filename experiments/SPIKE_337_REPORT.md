# Spike 337: does the razor-tail theorem predict Bayesian generalisation on real data with noise features?

**Date:** 2026-12-28 · **Status:** answered (HELD ×3; H337.1's light-tail half is within noise) · **Follows:** Spike 336 (Theorem 17); the "real-world consequence" step of the publication plan.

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

## Results

Run 2026-12-28 (`experiments/results/spike337.json`).

| ID | Verdict | Measured |
|---|---|---|
| H337.1 | **HELD** | Cauchy − Gauss = +0.034 (positive in 6/6 splits); Gauss − cube = +0.003 (positive in 3/6 splits) |
| H337.2 | **HELD** | drops from u = 0 to u = 300: cube 0.082 > Gauss 0.079 > Cauchy 0.042 |
| H337.3 | **HELD** | noise share of ‖θ‖²: cube 0.896 > Gauss 0.880 > Cauchy 0.052 |

Mean test accuracy:

| prior | u = 0 | 30 | 100 | 300 |
|---|---|---|---|---|
| cube | 0.969 | 0.941 | 0.925 | 0.887 |
| Gauss | 0.969 | 0.948 | 0.932 | 0.890 |
| Cauchy | 0.965 | 0.952 | 0.932 | 0.923 |

**Reading.**
- The heavy-tailed end of Theorem 17 has a clear real-data consequence. Under a Cauchy prior the posterior perceptron keeps about 5% of its weight on noise features, flat in u from 30 to 300. Under the other priors the share is 88–90%, close to the isotropic share u/d. With 300 noise features it loses half as much accuracy.
- The light-tailed contrast (cube against Gaussian, c = 1 against ½) is present in every aggregate, but it is far smaller than split-to-split variation. The verdict is HELD by the letter of the criteria, but it should not be cited as evidence for the factor 2 on real data.
- With 60 training points the likelihood dominates the angular prior except in its tails, so only the qualitative axis concentration of heavy tails shows.
- Context, not checked here: heavy-tailed shrinkage priors (horseshoe-type) are designed for sparse regression. That literature has not been read for this spike, so no comparison is claimed. What this spike shows is the route: the effect appears through the scale symmetry of a threshold unit, without any shrinkage parameter.
