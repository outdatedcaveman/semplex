# Spike 321: the slack-region theorem as a counting algorithm, tested on unseen direct counts (W = 4)

**Date:** 2026-12-28 · **Status:** answered (HELD ×2) · **Follows:** Spike 316 (P498), Theorem 15.

## Question

Theorem 15 rewrites every grid count of networks whose units are all needed as N_u(f) = Σ_c Φ_{A(c)}(u). Here A(c) ⊂ ℤ^w is the slack region of a relevant configuration, and Φ_A counts inert vectors whose subset sums stay in A. `experiments/spike321.py` implements this for [2,1] networks: units are grouped by table trajectory, and Φ is counted by a dynamic programme over attained subset sums, so the time does not depend on 2^u. Before registration it reproduced every counted cell tried (XOR at W = 2, u ≤ 4; all m = 3 classes at W = 2, u ≤ 4; f = 6, 25, 27 at W = 3, u ≤ 4, i.e. the compensation classes).

Two things are tested here:
1. whether the algorithm, and so the theorem, predicts a weight range never counted (W = 4);
2. whether the set of classes with compensation (non-box slack regions) is stable from W = 3 to W = 4.

## Predictions (committed in `experiments/results/spike321_pred.json` before the direct count)

| f | slack-region prediction, W = 4, u = 0…3 | box (no-compensation) formula |
|---|---|---|
| 6 | 258,800 · 1,085,792 · 3,524,848 · 9,527,328 | 258,800 · 835,088 · 2,322,992 · 5,684,688 |
| 22 | 44,000 · 170,496 · 522,176 · 1,349,856 | same |
| 24 | 85,400 · 301,848 · 869,336 · 2,140,632 | same |
| 25 | 74,600 · 254,936 · 719,560 · 1,759,800 | 74,600 · 251,816 · 711,464 · 1,744,488 |
| 27 | 163,600 · 578,064 · 1,632,016 · 3,948,048 | 163,600 · 488,848 · 1,289,360 · 3,049,488 |
| 30 | 24,000 · 52,224 · 99,712 · 173,376 | same |
| 60 | 78,400 · 304,704 · 937,024 · 2,433,600 | same |

## Setup

- **Direct counts.** The frozen `experiments/c/spike316_pair.c` at m = 3, W = 4, u = 0…3 (n ≤ 6).
- **Script.** `python -m experiments.spike321 run` / `analyse` → `experiments/results/spike321.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H321.1 | The slack-region algorithm predicts unseen counts exactly | all 28 cells equal | ≥ 3 cells differ |
| H321.2 | The compensating classes at W = 4 are exactly those at W = 3 | the classes with counts above the box formula are {6, 25, 27} | any other set |

1–2 differing cells in H321.1 is NEITHER.

## Results

Run 2026-12-28 (`experiments/results/spike321.json`). The direct count took 15 s; the slack-region predictions took about 5 min per function.

| ID | Verdict | Measured |
|---|---|---|
| H321.1 | **HELD** | 28/28 cells equal the slack-region prediction exactly |
| H321.2 | **HELD** | the classes above the box formula at W = 4 are exactly {6, 25, 27} |

**Reading.**
- The slack-region theorem is now confirmed on a weight range never counted, with no fitted constant, including the compensating classes whose slack regions are not boxes.
- The compensating set is stable from W = 3 to W = 4. f = 25's channel, which opened at W = 3, stays open.
- Because the algorithm's cost does not depend on 2^u, Theorem 15 gives exact counts at sizes that direct enumeration cannot reach. For example, at W = 3 (computed to u = 9; a consequence, not a verdict):
- six of the seven classes have degree exactly 4 = 2(W − 1), compensating ones included (F₄ > 0, F₅ = 0), so compensation adds networks without raising the capacity here;
- f = 30 has degree 2 (F = 2,880, 1,600, 320, 0, …), consistent with one unit having no slack in every decomposition (not yet checked).
