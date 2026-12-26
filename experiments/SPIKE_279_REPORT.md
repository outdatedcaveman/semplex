# Spike 279: a Riemann hypothesis for program counts? Real roots and interlacing (Copy-Frobenius CF3/CF4, replacing the κ/β test)

**Date:** 2026-12-26 · **Status:** answered (pre-registered in 5f63395; verdicts below) · **Uses:** Spike 274's frozen counts (m = 2) and Spike 278's counts (m = 3).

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

`python -m experiments.spike279 run` → `experiments/results/spike279.json`. Real-rootedness is decided by sympy's exact real-root count for every polynomial. Numeric and exact decisions disagree in 0 cases.

**Disclosure.** While Spike 278's s = 7 enumeration was still running, I counted the real roots of the 52 m = 2 polynomials of degree ≥ 2. That was part of this spike's pre-registered data, and 28 of them were not real-rooted. The criteria had been committed before that look and were not changed.

| ID | Verdict | Measured | Bar |
|---|---|---|---|
| H279.1 | **BROKEN** | 126 of 316 polynomials of degree ≥ 2 (39.9%) have non-real roots (m = 2: 28/52; m = 3: 98/264) | held 0%, broken ≥ 5% |
| H279.2 | **NEITHER** | 142 of 190 eligible consecutive pairs interlace (74.7%; m = 2: 16/24, m = 3: 126/166) | held ≥ 95%, broken < 70% |

- Every real root is negative; the largest is −1.32.
- Example: False at s = 4 is a cubic with one real root and a complex pair. The first failures appear at degree 3.

**What it means.**
- Program counts are log-concave (P445, P449) but **not** real-rooted. This is the same pattern as chromatic polynomials: log-concave by Huh's Hodge theory, not real-rooted in general.
- So the Riemann-hypothesis reading of CF3/CF4, "all Frobenius weights on a line", is refuted in its naive form.
- The Hodge-theoretic (Kähler) reading of CF9 survives.
- Partial interlacing (75%) hints at some ordering of zeros across sizes, but it is not a filtration.
- A weaker zero-location law could still hold: zeros in a fixed sector around the negative axis, a Lee–Yang-type region. That is listed as OC4 in `research/OCCAM_CORRESPONDENCE.md` and is untested.
