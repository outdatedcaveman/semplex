# Spike 326: the slack-region theorem with free units (the exponential case), tested on unseen counts

**Date:** 2026-12-28 · **Status:** answered (HELD) · **Follows:** Spike 321 (P503).

## Question

Theorem 15 was stated and tested for networks whose units are all needed (bounded slack regions, polynomial counts). With free units, as for constant, single-literal and threshold tasks, the regions are unbounded and the counts grow exponentially (Theorem 6). The generalisation folds each threshold into the shift. For relevant weights α and an output gate, let A′ be the set of pre-activation shifts under which the network computes f. A network with thresholds t and inert vectors β computes f on every slice iff every subset sum of β, minus t, lies in A′. So

  N_u(f) = Σ_{α, gate} Σ_{t ∈ [−nW, nW+1]^w} #{β : all subset sums of β lie in A′ + t},

which covers every f, with or without free units. `experiments/slackfree.py` implements this for [2,1] networks.
- Before registration it reproduced the frozen direct counts exactly for f = 0, 1, 6, 8, 15 at m = 2, W = 1, u ≤ 2.
- It also matched f = 0, 1, 6 at m = 2, W = 2, u = 2, and f = 0, 6, 22, 128, 170, 232 at m = 3, W = 1, u = 2. These include constant and free-unit functions whose counts grow exponentially.

## Predictions (m = 3, W = 1, u = 4; never counted)

| f | meaning | predicted N₄ |
|---|---|---|
| 0 | constant | 30,966,712,776 |
| 128 | x₁∧x₂∧x₃ | 356,648 |
| 232 | majority | 348,680 |
| 170 | x₁ | 350,008 |
| 22 | non-threshold, needs 2 units | 8 |
| 6 | non-threshold, needs 2 units | 32 |
| 30 | not realisable at W = 1 | 0 |
| 60 | x₂⊕x₃ (x₁ irrelevant) | 16 |
| 105 | 3-parity | 0 |

## Setup

- **Direct count.** The frozen `experiments/c/spike291_thresh.c` with m = 3, u = 4, W = 1 (n = 7).
- **Script.** `python -m experiments.spike326 run` / `analyse` → `experiments/results/spike326.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H326.1 | The free-unit slack-region formula is exact | all 9 direct counts equal the predictions | any differs |

## Results

Run 2026-12-28 (`experiments/results/spike326.json`). The direct count took 14 s; the predictions took 33 s.

| ID | Verdict | Measured |
|---|---|---|
| H326.1 | **HELD** | 9/9 direct counts equal the predictions, from 0 up to 30,966,712,776 |

**Reading.** The slack-region formula, with thresholds folded into the shift, is exact for every task type:
- constant tasks with two free units;
- threshold tasks with one free unit (exponential growth);
- two-unit tasks (constant at W = 1);
- unrealisable tasks.

Theorem 15 therefore covers the exponential regime (Theorem 6), not only the polynomial one.
