# Spike 324: the capacity law for all 39,552 three-neuron tasks, for every u (computer-assisted, C port)

**Date:** 2026-12-28 · **Status:** answered (HELD ×3) · **Follows:** Spike 323 (P505), Theorem 15.

## Question

Spike 323 proved the capacity law (via slack regions) for 568 of the 39,552 four-input tasks that need three unit-weight neurons. `experiments/c/spike324_cap.c` is a C port of the same computation, fast enough to cover all of them.

**Prediction.** Exactly the 160 absorbing tasks have positive capacity (96 with κ = 1, 64 with κ = 2); every other three-neuron task has κ = 0. That means N_u = N₀ for every u for 39,392 tasks: Theorem 3's constancy holds at width 3 for every task except the two absorbing classes.

## Setup

- **Code.** `experiments/c/spike324_cap.c` computes F₀…F₄ per task. Subset sums of ≤ 4 inert vectors stay inside the box [−4, 4]³. Checks before registration: f = 2450 → (384, 96, 0, 0, 0); f = 383 → (7,488, 1,968, 192, 0, 0); f = 6736 → (288, 0, …), all equal to Spike 323.
- **Tasks.** All 39,552 three-neuron tasks of Spike 302.
- **Cross-checks against counted data.** F₀ = N₀ (Spike 302, u = 0); N₀ + F₁ = N₁ (Spike 302, u = 1); N₀ + 2F₁ + F₂ = N₂ (Spike 313, u = 2), for every task.
- **Script.** `python -m experiments.spike324 run` / `analyse` → `experiments/results/spike324.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H324.1 | The enumeration reproduces all counted data | for all 39,552 tasks, F₀ = N₀, N₀ + F₁ = N₁ and N₀ + 2F₁ + F₂ = N₂ | any task fails |
| H324.2 | Positive capacity exactly on the 160 absorbers | κ > 0 iff the task is one of the 160 (κ = 1 for the 96 parity-gap tasks, κ = 2 for the 64 weight-2 tasks) | ≥ 1 other task with κ > 0, or an absorber with a different κ |
| H324.3 | Capacity never exceeds 2 at width 3, W = 1 | F₃ = 0 for all tasks | some F₃ > 0 |

## Results

Run 2026-12-28 (`experiments/results/spike324.json`, raw `spike324_raw.txt`), 4 parallel shards, all 39,552 tasks.

| ID | Verdict | Measured |
|---|---|---|
| H324.1 | **HELD** | 39,552/39,552 tasks reproduce the counted N₀, N₁ and N₂ exactly |
| H324.2 | **HELD** | κ = 0 for 39,392 tasks, κ = 1 for exactly the 96 parity-gap tasks, κ = 2 for exactly the 64 weight-2 tasks |
| H324.3 | **HELD** | F₃ = 0 for every task |

**Reading.** This is a complete, computer-assisted classification of the inert spectrum at width 3 (m = 4, unit weights), valid for every u:
- 39,392 tasks have N_u = N₀ for all u, so Theorem 3's exact constancy holds for all of them;
- 96 have N_u = 384 + 96u;
- 64 have N_u = 7,488 + 1,968u + 192·C(u, 2).

The refutation of exact constancy at width 3 (P483) is confined to exactly these two classes, and their counts are known in closed form.
