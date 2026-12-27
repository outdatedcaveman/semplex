# Spike 284: where do the zeros of program counts lie? Hurwitz stability and a Lee–Yang sector (Occam Correspondence OC4)

**Date:** 2026-12-27 · **Status:** pre-registered (this commit; Spike 279 computed only real-root counts and the largest real root, not the positions of complex roots) · **Data:** the frozen polynomials of Spikes 274 (m = 2) and 278 (m = 3).

## Question

Spike 279 refuted real-rootedness: 40% of program counts have complex roots. OC4 proposes a weaker, Lee–Yang-type law: the zeros stay in a fixed sector away from the positive real axis, uniformly in size and task.

The boldest version is **Hurwitz stability**: every zero has negative real part.

## Quantities

For every P_{s,f}(u) of degree ≥ 1, compute its roots numerically (numpy) and record:
- max Re(z), with any root of |Re(z)| < 1e-9 checked exactly;
- θ(s, f) = min over roots of |arg z| ∈ [0, π], the angular distance of the zeros from the positive real axis.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H284.1 | Hurwitz stability: every zero of every program count has Re(z) < 0 | 100% of polynomials | ≥ 1% of polynomials have a zero with Re(z) ≥ 0 |
| H284.2 | No drift toward the positive axis | At m = 3, min over f of θ(7, f) ≥ min over f of θ(5, f) − 0.1 rad | It is below the s = 5 minimum by more than 0.3 rad |

Between the bounds is NEITHER. Also reported: the global min θ for each (m, s), and the root closest to the positive axis.

**What a verdict means.**
- **H284.1 holds:** program counts are stable polynomials in the Hurwitz sense. That is a strong structural property, stronger than log-concavity in one direction and different from real-rootedness.
- **H284.2:** asks whether larger programs push zeros toward the positive axis, which is where a Lee–Yang phase transition would sit.

## Results

(to be filled after the run)
