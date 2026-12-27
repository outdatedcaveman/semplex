# Spike 287: is the Hurwitz stability of program counts just strong log-concavity? (null check on P455; follows Spike 284)

**Date:** 2026-12-27 · **Status:** pre-registered (this commit, before any coefficient-ratio computation) · **Follows:** Spike 284 (P455) · **Data:** frozen polynomials of Spikes 274 (∧/∨, m = 2), 278 (∧/∨, m = 3) and 286 (∧/⊕, m = 2).

## Question

Spike 284 found that every program-count polynomial is Hurwitz-stable, with all zeros at Re ≤ −1.196. The result may say less than it seems:
- quadratics with positive coefficients are always Hurwitz-stable;
- for any degree, a sufficient condition on coefficient ratios alone (Katkova–Vishnyakova 2008) guarantees Hurwitz stability: a_{k−1}·a_{k+2} ≤ β·a_k·a_{k+1} for all k, with β ≈ 0.4655.

If the counts satisfy that condition, stability is a consequence of strongly decreasing coefficient ratios, i.e. of strong log-concavity. It would then not be an independent structural fact.

## Quantities

For every polynomial with ≥ 4 positive coefficients (degree ≥ 3), the ratio
ρ_max = max_k a_{k−1}·a_{k+2} / (a_k·a_{k+1}).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H287.1 | Stability is explained by coefficient ratios (null) | ρ_max ≤ 0.4655 in every polynomial of degree ≥ 3 | ρ_max > 0.4655 in ≥ 10% of them |
| H287.2 | Hurwitz stability extends to the ∧/⊕ basis | All Spike 286 polynomials of degree ≥ 1 have all zeros with Re < 0 | ≥ 1% have a zero with Re ≥ 0 |

Between the bounds is NEITHER.
- Also reported: the share of Spike 284's 538 polynomials of degree ≤ 2, for which stability is automatic, and the distribution of ρ_max.

**What a verdict means.**
- **H287.1 holds:** P455's Hurwitz stability is a corollary of strong log-concavity of the counts. The open structural question becomes why the ratios decay that fast, not why the zeros avoid a half-plane.
- **H287.1 breaks:** stability is not explained by the ratio criterion, and P455 stands as an independent property.

## Results

(to be filled after the run)
