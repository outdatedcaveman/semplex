# Spike 341: does depth act as a tail exponent on real data?

**Date:** 2026-12-28 · **Status:** pre-registered · **Follows:** Spike 337 (P519); Proposition 19 in `research/RAZOR_LAW.md`.

## Question

Proposition 19 says a weight that is a product of L Gaussian factors has the tail exp(−(L/2)|x|^{2/L}). Under exact correctness, Theorem 18 then places depth 1 in the factorial phase, depth 2 on the MDL line and depth 3 in the stretched phase. On real data with many irrelevant features, a deeper diagonal factorisation should therefore keep less weight on noise and lose less accuracy. This transfers the theory heuristically: real labels are not exactly computable.

## Design

- Spike 337's setting exactly: breast-cancer data, 30 standardised features, intercept, u ∈ {0, 100, 300} N(0,1) noise features. Same 6 splits and noise seeds, 60 training points, label-noise likelihood ε = 0.1.
- Prior: θ_j = ∏_{l=1}^{L} w_{jl}, with w_{jl} i.i.d. N(0,1), for L = 1, 2, 3.
- Sampler: exact Gibbs on each factor (given the others, θ_j is linear in w_{jl}). 900 sweeps, burn-in 300, thinning 6. Prediction is the posterior majority vote.
- *Check before registration.* On a 2-d toy posterior with L = 2, the sampler gives P(θ₁ > 0) = 0.2673 against 0.2659 by importance sampling from the prior (4·10⁶ draws). A first numerical-grid reference gave 0.159; it was wrong and was replaced by the importance-sampling reference. A cross-check of that reference gave 0.2663. One L = 3, u = 300 chain of 60 sweeps takes 0.8 s.

## Hypotheses (u = 300)

| ID | Hypothesis | Held if | Broken otherwise |
|---|---|---|---|
| H341.1 | deeper keeps less weight on noise | posterior mean noise share of ‖θ‖²: L1 > L2 > L3 | |
| H341.2 | deeper generalises better | mean test accuracy: L3 > L2 > L1 | |
| H341.3 | deeper degrades less | mean drop acc(u=0) − acc(u=300): L1 > L2 > L3 | |
