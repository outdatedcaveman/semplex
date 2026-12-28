# Spike 316: does Theorem 12's slack-budget law extend to three inputs, and where does it fail? (leaps L2, L6)

**Date:** 2026-12-28 · **Status:** answered (HELD, BROKEN, HELD) · **Follows:** Spike 314 (P495, Theorem 12), Spike 313 (P497).

## Question

Theorem 12 counts XOR networks exactly by assuming that each hidden unit keeps its own slice table on every inert slice (no compensation), so the units' inert headroom multiplies. For a general function f of m = 3 inputs that needs both units of a [2,1] network (f is not a threshold function), the same assumption gives a closed **no-compensation formula**:

  N_u^pred(f) = Σ over the 8 AND/OR-literal gates g, and over pairs of slice tables (T_a, T_b) with g(T_a, T_b) = f, of σ_{T_a}(u) · σ_{T_b}(u),

where σ_T(u) = Σ_{(α, t) realising T} C_{p,n}(u). Here p = t − 1 − max over off rows of α·x, and n = min over on rows of α·x − t (the unit's slack). Every unit has p + n ≤ W − 1, because some on-row and off-row differ in one coordinate. So the formula is a polynomial of degree ≤ 2(W − 1) in u.

## Setup

- **Counter.** `experiments/c/spike316_pair.c`, the same network family as `spike291_thresh.c`. It counts only the 8 gates that read both units, which are the only ones that can compute a non-threshold f.
  - Validation before registration: it reproduces the frozen Spike 290 counts for all 126 realisable non-threshold 3-input functions at W = 1, u = 0…3 (504 cells), and the XOR counts of Spike 291 (W = 2, u ≤ 4).
- **Functions.** One representative of each NPN class of non-threshold 3-input functions: f = 6, 22, 24, 25, 27, 30, 60. Class 105 (3-parity) is not realisable at width 2. Counts are NPN-invariant for non-threshold f.
- **Disclosure (data seen before registration).** At W = 2, u = 0…3 I computed both the counts and the formula, as a development check.
  - The formula is exact for f = 22, 24, 25, 30, 60.
  - It falls short for f = 6 (counted 2,208 / 3,728 / 5,632 / 7,920; formula 2,208 / 3,392 / 4,832 / 6,528) and f = 27 (counted 1,312 / 2,016 / 2,848 / 3,808; formula 1,312 / 1,952 / 2,720 / 3,616). In those two classes, units do compensate for each other.
  - All the seen W = 2 sequences are polynomials of degree ≤ 2.
  - Everything below is tested only on unseen cells: W = 2 at u = 4, and W = 3 at u = 0…4.
- **Script.** `python -m experiments.spike316 run` / `analyse` → `experiments/results/spike316.json`.

## Predictions (computed before the counted run)

| f | W = 2, u = 4 (quadratic extrapolation) | W = 3, u = 0…4 (no-compensation formula) |
|---|---|---|
| 6 | 10,592 | 34,032 · 76,048 · 151,728 · 276,432 · 468,592 |
| 22 | 1,904 | 6,048 · 15,680 · 33,920 · 64,800 · 113,120 |
| 24 | 2,336 | 10,968 · 25,688 · 51,800 · 93,912 · 157,400 |
| 25 | 2,288 | 9,768 · 22,376 · 44,840 · 81,384 · 137,000 |
| 27 | 4,896 | 21,136 · 44,304 · 84,624 · 149,776 · 248,976 |
| 30 | 272 | 2,880 · 4,480 · 6,400 · 8,640 · 11,200 |
| 60 | 3,600 | 10,816 · 28,224 · 61,504 · 118,336 · 207,936 |

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H316.1 | Degree ≤ 2(W − 1) at W = 2 (out of sample) | N₄ equals the quadratic extrapolation for all 7 classes | ≥ 2 classes differ |
| H316.2 | The no-compensation formula is exact for the five non-compensating classes at a new weight range | all 25 cells (f = 22, 24, 25, 30, 60; W = 3; u = 0…4) equal the formula | ≥ 3 cells differ |
| H316.3 | Compensation is a property of the function class, not of W | at W = 3: f = 6 and 27 equal the formula at u = 0 and exceed it at every u = 1…4 | f = 6 or 27 equals the formula at some u ≥ 1, or falls below it |

Exactly 1 class (H316.1) or 1–2 cells (H316.2) differing is NEITHER.

## Results

Run 2026-12-28 (`experiments/results/spike316.json`).

| f | W = 2, u = 4 (counted) | W = 3, u = 0…4 (counted) | excess over the no-compensation formula |
|---|---|---|---|
| 6 | 10,592 | 34,032 · 93,664 · 210,864 · 414,816 · 740,848 | 0 · 17,616 · 59,136 · 138,384 · 272,256 |
| 22 | 1,904 | 6,048 · 15,680 · 33,920 · 64,800 · 113,120 | 0 · 0 · 0 · 0 · 0 |
| 24 | 2,336 | 10,968 · 25,688 · 51,800 · 93,912 · 157,400 | 0 · 0 · 0 · 0 · 0 |
| 25 | 2,288 | 9,768 · 22,552 · 45,192 · 81,912 · 137,704 | 0 · 176 · 352 · 528 · 704 |
| 27 | 4,896 | 21,136 · 50,064 · 100,368 · 180,496 · 300,432 | 0 · 5,760 · 15,744 · 30,720 · 51,456 |
| 30 | 272 | 2,880 · 4,480 · 6,400 · 8,640 · 11,200 | 0 · 0 · 0 · 0 · 0 |
| 60 | 3,600 | 10,816 · 28,224 · 61,504 · 118,336 · 207,936 | 0 · 0 · 0 · 0 · 0 |

| ID | Verdict | Measured |
|---|---|---|
| H316.1 | **HELD** | all 7 classes equal the quadratic extrapolation at W = 2, u = 4 |
| H316.2 | **BROKEN** | f = 22, 24, 30, 60 exact at W = 3 (20/20 cells); f = 25 exceeds the formula by exactly 176·u (4 cells differ) |
| H316.3 | **HELD** | f = 6 and 27 equal the formula at u = 0 and exceed it at every u = 1…4 |

**Reading.**
- *Degree law.* At W = 2 every 2-unit class is a polynomial of degree ≤ 2 = 2(W − 1) in u, out of sample.
- *The no-compensation formula is exact for four of the seven classes* at both W = 2 and W = 3, now 35 counted cells with no adjustable constant. That makes Theorem 12's mechanism general, not special to XOR.
- *Compensation depends on resolution, so H316.2's premise is refuted.* f = 25 has no compensation at W = 2 but gains it at W = 3, with an excess of exactly 176 per inert input (linear: capacity-1 compensation). f = 6 and f = 27 compensate at both resolutions, and their W = 3 excess grows faster than linearly.
- So there is a second, resolution-dependent channel through which inert weights enter: one unit's inert shift can be absorbed because the other unit masks the rows it disturbs. Which classes have it depends on W, and the channel can switch on as resolution grows.

**Post-hoc identification of the compensation channel (f = 25, W = 3, u = 1; not a verdict).** I enumerated by brute force (`scratchpad` script, all unit pairs and the 8 gates) the networks in which some literal's slice table differs between y = 0 and y = 1. There are exactly 176 of them, equal to the excess. In every one, a single literal flips at a single row, the all-ones row x = 111 (e.g. 11011100 ↔ 11011101). That is an off-row of f on which the partner literal is 0, so the AND gate masks the flip. Compensation is therefore a **masked flip**: a unit may move one row across its threshold under an inert input wherever the partner unit already fixes the output. For this, some unit realising the decomposition needs that row at margin exactly 1 while every other row keeps its side. At W = 2 no masked flip exists for f = 25 (its excess is 0 there), so the channel opens only at W = 3. Which margin patterns a weight range allows is the likely reason; this is not yet proved.

