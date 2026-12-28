# Spike 323: a computer-assisted proof that gauge capacity holds for every u (Theorem 15 at width 3)

**Date:** 2026-12-28 · **Status:** answered (HELD ×3) · **Follows:** Spike 317 (P499), Theorem 15 (slack regions).

## Question

Spike 317 confirmed the capacity law at u = 3. Proposition 14's capacity bounds were argued only for the parity gap and are unproved for weight emulation. Theorem 15 turns the bound into a finite computation. For each task f:
1. enumerate every relevant configuration c that computes f: three unit trajectories plus an output gate (units constant on the slice y = 0 are impossible when w* = 3);
2. build its slack region A(c) ⊂ ℤ³;
3. compute the full-support counts F_k until they vanish.

Then N_u(f) = Σ_k C(u, k) F_k holds for **all** u, not only the counted ones.

## Setup

- **Code.** `experiments/spike323.py`: trajectories over threshold shifts in [−6, 6] (beyond which every unit is constant), output gates as in `spike292_w3.c`, and the F_k dynamic programme up to k = 5.
- **Tasks.** All 96 parity-gap tasks, all 64 weight-2 tasks, and 408 non-absorbing three-neuron tasks: the 8 of Spike 317 plus 400 drawn with seed 323.
- **Disclosure.** Two development runs before registration: f = 2450 (parity gap) gave F = (384, 96, 0, …); f = 383 (weight-2) gave F = (7,488, 1,968, 192, 0, …).
- **Script.** `python -m experiments.spike323 run` / `analyse` → `experiments/results/spike323.json`.

## Predictions and kill criteria

| ID | Prediction | Held if | Broken if |
|---|---|---|---|
| H323.1 | Parity gap: F = (384, 96, 0, …), κ = 1, so N_u = 384 + 96u for all u | all 96 tasks | ≥ 5 differ |
| H323.2 | Weight-2: F = (7,488, 1,968, 192, 0, …), κ = 2, so N_u = 7,488 + 1,968u + 192·C(u, 2) for all u | all 64 tasks | ≥ 5 differ |
| H323.3 | Non-absorbing: κ = 0 and F₀ = N₀ (Spike 302), so N_u = N₀ for all u | all 408 tasks | ≥ 5 differ |

Between 1 and 4 exceptions is NEITHER.

**What a verdict means.** If held, the capacity law at width 3 is *proved* for these 568 tasks and every u. The proof is computer-assisted: it relies on the correctness of the enumeration, which is cross-checked by F₀ = N₀ and by the counted u ≤ 3 values.

## Results

Run 2026-12-28 (`experiments/results/spike323.json`, raw `spike323_raw.jsonl`).

**Execution note.** The sequential run was slow on the weight-2 tasks. The 400 sampled non-absorbing tasks were therefore computed in three parallel shards by the same `task()` function, and merged into the raw file once the sequential run had reached the non-absorbing list. The 4 tasks computed by both agreed exactly, and the sequential process was then stopped. No code or criterion changed.

| ID | Verdict | Measured |
|---|---|---|
| H323.1 | **HELD** | 96/96 parity-gap tasks: F = (384, 96, 0, 0, 0, 0), κ = 1 |
| H323.2 | **HELD** | 64/64 weight-2 tasks: F = (7,488, 1,968, 192, 0, 0, 0), κ = 2 |
| H323.3 | **HELD** | 408/408 non-absorbing tasks: κ = 0, F₀ = N₀ |

**Reading.** By Theorem 15, these 568 tasks satisfy, for every u:
- parity gap: N_u = 384 + 96u;
- weight emulation: N_u = 7,488 + 1,968u + 192·C(u, 2);
- non-absorbing: N_u = N₀.

So the capacity law of Proposition 14 is **proved** for them, computer-assisted. Proposition 14's open capacity-2 bound for weight emulation is closed by exhaustive computation. Correctness rests on the enumeration, which is cross-checked by F₀ = N₀ for all 568 tasks and by the counted u ≤ 3 values of Spikes 302, 313 and 317.
