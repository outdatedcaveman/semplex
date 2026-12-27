# Spike 310: a phase transition to the minimal mechanism in program space, and its absence in gradient descent (leaps L4 + L1′)

**Date:** 2026-12-27 · **Status:** answered (HELD ×2) · **Follows:** Spike 308 (P490), `research/LEAPS.md` (L4, L1′).

## Question

Under the uniform weight measure, a network with an extra *used* unit loses about a factor of u! in volume (Theorem 7). Among all real-weight [2,1] threshold networks computing AND (w* = 1), the volume share of networks using exactly one live unit should therefore rise steeply with u: a phase transition from mixed mechanisms to the minimal one (L4). Gradient descent on the same kind of tasks stays flat near 60% (Spike 308), so the volume razor and GD separate along u (L1′).

## Setup

- **Estimator.** `experiments/c/spike309_is.c`, uniform prior (PRIOR = 0), task AND. For each valid network the live width is computed at y = 0. A unit is live if it is non-constant over x and flipping it changes the output on some row, matching ablation-to-mean liveness. The importance-weighted share with live width 1 is reported.
- **Range.** u = 0…6; two seeds (A: 310000 + u, B: 310500 + u); 10⁵ passing relevant draws per cell.
- **Disclosure.** Dev runs with seed 7: live-1 share 0.867, 0.934, 0.980, 0.989, 0.993 at u = 0, 1, 2, 3, 4. An earlier liveness definition that counted constant units was corrected before registration.
- **Script.** `python -m experiments.spike310 run` / `analyse` → `experiments/results/spike310.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H310.1 | Phase transition to the minimal mechanism | the live-1 share is non-decreasing in u (tolerance 0.01) and ≥ 0.98 at u = 4 | share at u = 4 ≤ share at u = 0 |
| H310.2 | The volume razor separates from GD along u | (volume share at u = 6 − at u = 0) − (GD minimal-width rate at u = 6 − at u = 0, Spike 308: +0.030) ≥ 0.05 | ≤ 0 |

Between the bounds is NEITHER. Caveat stated in advance: Spike 308's GD runs use width-8 tanh networks on 4-input atlas tasks, not [2,1] threshold networks on AND. H310.2 compares directions of change, not levels.

## Results

Run 2026-12-27 (`experiments/results/spike310.json`), 14 cells, 10⁵ passing draws each.

| u | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| live-1 share (pooled) | 0.870 | 0.927 | 0.957 | 0.972 | 0.995 | 0.998 | 0.999 |
| seed A / B | 0.871 / 0.869 | 0.927 / 0.928 | 0.951 / 0.962 | 0.975 / 0.969 | 0.995 / 0.996 | 0.997 / 0.998 | 1.000 / 0.999 |

| ID | Verdict | Measured |
|---|---|---|
| H310.1 | **HELD** | monotone; 0.995 at u = 4 (bar 0.98) |
| H310.2 | **HELD** | volume share +0.130 from u = 0 to 6, GD +0.030: separation 0.100 (bar 0.05) |

**Reading.**
- Under the uniform measure, the non-minimal mechanisms' share falls from 13% to 0.06% over six irrelevant inputs, roughly a factor of 3 per input, steepest between u = 3 and 4. That is the predicted transition into the minimal phase.
- Gradient descent shows no such movement (Spike 308). The volume razor tightens with irrelevant inputs and SGD does not; the gap is a u-indexed measure of how far SGD is from a Bayesian sampler.
- Caveat: the two sides use different architectures and tasks (stated in advance). The dev run's u = 2 value, 0.980, lies above both counted seeds (0.951, 0.962). Weighted shares at small u carry more sampling noise than the seed agreement at other u suggests.
