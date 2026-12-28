# Spike 336: does the prior's tail set the irrelevant-input razor (Theorem 17)?

**Date:** 2026-12-28 · **Status:** pre-registered · **Follows:** Spikes 309, 318, 320 (P491, P501, P502); Theorem 17 in `research/NETWORK_CODIMENSION.md`.

## Question

Every earlier razor measurement used priors of bounded support: uniform on [−1, 1], or Laplace truncated to [−1, 1]. A threshold unit is scale invariant, so with an unbounded prior the active weights can grow and make room for the inert weights. Theorem 17 (paper proof, one needed unit) predicts that the leading coefficient c in −log P_u = c·u log u + O(u) is set by the tail of the active weights' prior:

- bounded support: c = 1;
- exp(−|x|^β) with β > 1: c = 1 − 1/β (generalised normal β = 4: 0.75; Gaussian: 0.5);
- Laplace: c = 0, with −log P_u = Θ(u);
- Cauchy: −log P_u = Θ(log u), about 3 log u for AND, since three active coordinates must be large together.

## Design

- One threshold unit computing AND(x₁, x₂) for all values of u inert inputs.
- Active parameters (a₁, a₂, b) are i.i.d. from the prior under test: uniform[−1, 1], generalised normal β = 4, N(0, 1), Laplace(0, 1), or Cauchy.
- Inert weights are i.i.d. Laplace(0, 1), so the inert sums have exact gamma CDFs. Theorem 17 says the inert prior enters only through its density at 0 and its mean, so the tail effect is isolated in the active weights.
- P_u is computed by deterministic quadrature in log space (`experiments/spike336.py`, docstring). There is no Monte Carlo in the estimate.
- u = 8, 16, 32, 64, 128.
- Statistic: c_eff(u) = [L(2u) − 2L(u)]/(2u ln 2) with L = −log P_u. It cancels the O(u) term exactly; the remaining corrections are O(u^{−1/2}).

**Checks before registration** (`python -m experiments.spike336 check`, plus a per-dimension convergence scan):
- *Spline table:* log G_u at u = 128 agrees with direct evaluation to within 1.5·10⁻⁵.
- *Quadrature against plain Monte Carlo at u = 4* (4·10⁶ draws each):

  | prior | P_4 by quadrature | P_4 by Monte Carlo | z |
  |---|---|---|---|
  | uniform | 5.197e−6 | 5.5e−6 ± 1.2e−6 | −0.26 |
  | gen. normal β = 4 | 4.389e−6 | 4.0e−6 ± 1.0e−6 | +0.39 |
  | Gaussian | 1.902e−5 | 2.0e−5 ± 0.22e−5 | −0.44 |
  | Laplace | 2.590e−5 | 2.83e−5 ± 0.27e−5 | −0.88 |
  | Cauchy | 6.502e−5 | 7.08e−5 ± 0.42e−5 | −1.36 |

- *Refinement at u = 128.* The first version moved log P by 0.17–0.33 when the nodes were doubled.
  - The scan located the problem in the η direction: μ₋ = 1 − max(α₁, α₂) has a kink at η = ½, which Gauss–Legendre crosses badly. For the uniform prior, the trapezoid rule in t was also inaccurate at the support edge r = 1.
  - Fixed before any test value was computed: η is now split at ½, and the uniform prior uses Gauss–Legendre in t on [−14, −2] ∪ [−2, 0].
  - After the fix, doubling every dimension moves log P_128 by 1·10⁻⁴ (Gaussian), 9·10⁻⁶ (uniform) and 3·10⁻³ (Cauchy). That is well below the c_eff resolution needed, since an error of 0.01 in L shifts c_eff by about 10⁻⁴.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken otherwise |
|---|---|---|---|
| H336.1 | bounded support: c = 1 | \|c_eff(64→128) − 1\| ≤ 0.10, and it is closer to 1 than c_eff(16→32) or within 0.05 | |
| H336.2 | generalised normal β = 4: c = 0.75 | same with 0.75 | |
| H336.3 | Gaussian: c = 0.5 | same with 0.5 | |
| H336.4 | Laplace: Θ(u) | \|c_eff(64→128)\| ≤ 0.10 and L(128)/128 ≤ 1.2·L(64)/64 | |
| H336.5 | Cauchy: Θ(log u) | c_eff(64→128) ≤ 0.05 and 1 ≤ L(128) − L(64) ≤ 4 | |
| H336.6 | tail ordering | c_eff(64→128): uniform > β4 > Gaussian > Laplace | |

If H336.2–H336.5 are held, P501's general reading ("sparsity-promoting densities such as the Laplace/L1 prior stay on the factorial side") is restricted to bounded support by a correction claim. The atom-versus-density dichotomy becomes the bounded-support slice of the tail classification.
