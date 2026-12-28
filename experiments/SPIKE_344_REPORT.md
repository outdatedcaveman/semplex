# Spike 344: the razor law for two needed units (XOR)

**Date:** 2026-12-28 · **Status:** pre-registered · **Follows:** Spikes 336, 338 (one unit); Corollary 17a, Conjecture 17b, Theorem 12.

## Question

Theorem 12's no-compensation argument uses only threshold logic, so it holds for real weights. A [2,1] network computes XOR on every inert slice iff its output gate g is an AND/OR of literals and its two units keep the matching tables independently. So, exactly:

  P_net(u) = Σ_g P(g) · Σ_{(T1,T2): g(T1,T2) = XOR} P_T1(u)·P_T2(u)

Here P_AND = P_NAND, P_OR = P_NOR, and every one-point table equals P_ONEPT, by symmetries of the i.i.d. symmetric prior. Theorem 17 gives each table the coefficient (1 − 1/β), so XOR should have **2(1 − 1/β)**: 2 (uniform), 1.5 (exp(−x⁴)), 1 (Gaussian), 0 (Laplace). These are the w* = 2 cases of the multi-unit claim (Conjecture 17b) for an architecture without masked flips.

## Design

- Active and output parameters i.i.d. from the prior under test; inert weights Laplace(0,1); p = 1.
- P_T(u) for T ∈ {AND, OR, ONEPT} comes from `experiments/razorquad3.py`: each table's cone is mapped onto the AND cone by an input or unit negation, which is linear with |det| = 1.
- P(g) for the output gate comes from Monte Carlo (4·10⁶ draws; it does not depend on u).
- u = 32, 64, 128, 256. c is a four-parameter fit on these four points.

**Checks before registration** (`check`):
- *Table quadrature against Monte Carlo at u = 2* (4·10⁶ draws each), with uniform, Gaussian and Laplace priors × AND/OR/ONEPT. The first version under-estimated P by about 2% (z down to −3.2). The cause was the trapezoid endpoint error of the radial map at ξ = 1. The fixed grid gives AND 5.273e−4 against 5.28e−4, OR 3.545e−3 against 3.550e−3, ONEPT 2.658e−3 against 2.650e−3 (Laplace), and is unchanged under doubling.
- *Factorisation against full-network Monte Carlo* (Gaussian prior, 2·10⁷ [2,1] networks per u, all 2^u slices checked):

  | u | formula | full-network MC | z |
  |---|---|---|---|
  | 0 | 4.747e−4 | 4.770e−4 ± 0.049e−4 | −0.46 |
  | 1 | 3.363e−5 | 3.13e−5 ± 0.13e−5 | +1.86 |
  | 2 | 2.03e−6 | 1.90e−6 ± 0.31e−6 | +0.43 |
  | 3 | 1.08e−7 | 1.0e−7 ± 0.7e−7 | +0.11 |

  The exact two-unit factorisation holds for real weights.
- *Refinement at u = 256:* changes ≤ 10⁻¹⁰.

## Hypotheses

| ID | Hypothesis | Held if |
|---|---|---|
| H344.2 | XOR, uniform: c = 2 | \|c − 2\| ≤ 0.05 |
| H344.3 | XOR, exp(−x⁴): c = 1.5 | \|c − 1.5\| ≤ 0.05 |
| H344.4 | XOR, Gaussian: c = 1 | \|c − 1\| ≤ 0.05 |
| H344.5 | XOR, Laplace: c = 0 (MDL line) | \|c\| ≤ 0.05 |
| H344.6 | every table has the one-unit coefficient | all 12 (prior, table) c within 0.03 of 1 − 1/β |

Each hypothesis is broken otherwise. (H344.1, the factorisation, was settled by the check above before registration, so it is not a verdict.)
