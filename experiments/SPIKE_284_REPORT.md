# Spike 284: where do the zeros of program counts lie? Hurwitz stability and a Lee–Yang sector (Occam Correspondence OC4)

**Date:** 2026-12-27 · **Status:** answered (pre-registered in 9647bf9; verdicts below) · **Data:** the frozen polynomials of Spikes 274 (m = 2) and 278 (m = 3).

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

`python -m experiments.spike284 run` → `experiments/results/spike284.json`. 538 polynomials of degree ≥ 1 (m = 2 and 3, s ≤ 7).

| ID | Verdict | Measured | Bar |
|---|---|---|---|
| H284.1 | **HELD** | 0 of 538 polynomials have a zero with Re ≥ 0. The largest real part of any zero is −1.196 | held 100%; broken ≥ 1% |
| H284.2 | **NEITHER** | min θ at m = 3: 3.030 (s = 5) → 2.902 (s = 7), a drop of 0.128 rad | held drop ≤ 0.1; broken drop > 0.3 |

Minimum angular distance from the positive axis, by size:

| | s = 4 | s = 5 | s = 6 | s = 7 |
|---|---|---|---|---|
| m = 2 | 3.025 | 2.964 | 2.842 | 2.771 |
| m = 3 | 3.067 | 3.030 | 2.951 | 2.902 |

The closest zero overall is for False at s = 7, m = 2: −1.70 ± 0.66i.

**What it means.**
- Every program count computed is **Hurwitz-stable with margin**: all zeros lie in Re(z) ≤ −1.19.
- This is a strong, unexpected structural property. Spike 279 showed the zeros are not real, but they stay clear of the imaginary axis.
- Together with log-concavity (P445, P449) it points to a stability-type structure, such as a Hurwitz or half-plane property of the multivariate count. A proof would need such a structure.
- The zeros do drift slowly toward the positive axis as s grows, about 0.05–0.1 rad per size step. Whether they converge to a limiting angle, a Lee–Yang sector, or reach it, a phase transition, is open.
- Both statements are limited to s ≤ 7.
