# Spike 279: a Riemann hypothesis for program counts? Real roots and interlacing (Copy-Frobenius CF3/CF4, replacing the κ/β test)

**Date:** 2026-12-26 · **Status:** pre-registered (this commit, before any root of any program-count polynomial has been computed) · **Uses:** Spike 274's frozen counts (m = 2) and Spike 278's counts (m = 3).

## Why this replaces the κ/β test

The programme (§7, and the "next" field of gap S2) proposed testing CF4 by checking whether κ/β is a rational "weight step". The weight step was never defined independently. Any fitted ratio is close to some small rational, so that test could not fail.

The weights of a polynomial count are literally visible in its roots, so this spike tests the Riemann-hypothesis form directly.

A polynomial with non-negative coefficients and only real roots has all roots ≤ 0. Its coefficients are then log-concave by Newton's inequalities. Real-rootedness is therefore strictly stronger than the log-concavity that held in Spike 274. Precedents:
- real-rootedness holds for matching polynomials (Heilmann–Lieb);
- it fails for general chromatic polynomials.

## Hypotheses and kill criteria

P_{s,f}(u) is as in Spikes 274 and 278. Roots are computed numerically (numpy, companion matrix). A root counts as real if |Im| ≤ 1e-7·(1 + |root|). Borderline cases are confirmed with sympy's exact real-root count (`sympy.real_roots`).

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H279.1 | RH form: every program-count polynomial is real-rooted | All P_{s,f} of degree ≥ 2 (m = 2 and m = 3) have only real roots | ≥ 5% of them have a non-real root |
| H279.2 | Interlacing across sizes (a "weight filtration") | For ≥ 95% of pairs (P_{s,f}, P_{s+1,f}) with degrees d ≥ 1 and d+1, both real-rooted, the roots interlace | < 70% interlace |

Between the bounds is NEITHER.

**What a verdict means.**
- **H279.1 holds:** program counts have their "Frobenius eigenvalues" on a line, which is the shape of a Riemann hypothesis. It would point to a hidden stable-polynomial or Lorentzian structure behind computation.
- **H279.1 breaks:** the counts are log-concave without being real-rooted, as for chromatic polynomials. The Hodge-theoretic (Kähler) reading of CF9 survives; the RH reading does not.

## Results

(to be filled after the run)
