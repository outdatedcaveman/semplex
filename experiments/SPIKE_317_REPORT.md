# Spike 317: gauge capacity at u = 3, linear for the parity gap, quadratic for weight emulation? (leap L6)

**Date:** 2026-12-28 · **Status:** pre-registered (no counted run yet) · **Follows:** Spike 313 (P497).

## Question

At m = 4, width 3 (unit weights), Spike 313 found two absorption mechanisms:
- the parity gap (slice with a gap): N = 384, 480, 576 at u = 0, 1, 2, exactly linear;
- weight-2 emulation: N = 7,488, 9,456, 11,616, with second difference 192.

**Capacity conjecture.** A mechanism of capacity c lets at most c inert weights be non-zero in any network computing f. Then N_u is a polynomial of degree c in u: N_u = Σ_{k ≤ c} C(u, k)·Δ_k. Spike 313's data give c = 1 for the parity gap and suggest c = 2 for weight emulation. u = 3 is the first cell where c = 2 and c ≥ 3 differ.

## Setup

- **Counter.** `experiments/c/spike317_w3f.c`, exact for one f at a time, in the same family as `spike292_w3.c`. It uses an exact filter: fixing the inert inputs to any value turns a network for f into a u = 0 network for f, so every slice restriction of every unit must be a unit table that occurs in some u = 0 network for f. The frozen counter is limited to m + u ≤ 6, so u = 3 needs this one.
  - Validation before registration: it reproduces the frozen Spike 302/313 counts for 24 functions (8 parity-gap, 8 weight-2, 8 non-absorbing) at u = 0, 1, 2 (72 cells, 0 mismatches), and f = 383.
- **Functions.** All 96 parity-gap tasks, all 64 weight-2 tasks, and the 8 non-absorbing three-neuron tasks used in validation (seed 317: 6736, 12434, 38244, 40584, 45474, 46689, 53632, 55083).
- **Script.** `python -m experiments.spike317 run` / `analyse` → `experiments/results/spike317.json`.

## Predictions (u = 3)

- Parity gap, capacity 1: N₃ = 384 + 3·96 = **672**.
- Weight emulation, capacity 2: N₃ = 7,488 + 3·1,968 + 3·192 = **13,968**.
- Non-absorbing: N₃ = N₀.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H317.1 | Parity gap has capacity 1 | all 96 parity-gap tasks have N₃ = 672 | ≥ 5 tasks differ |
| H317.2 | Weight emulation has capacity 2 | all 64 weight-2 tasks have N₃ = 13,968 | ≥ 5 tasks differ |
| H317.3 | Non-absorbers stay constant | all 8 have N₃ = N₀ | ≥ 2 differ |

Between the bounds is NEITHER.

## Results

(none yet)
