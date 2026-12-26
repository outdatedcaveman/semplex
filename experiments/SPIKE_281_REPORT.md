# Spike 281: do networks climb the codimension ladder during training? (Copy-Frobenius CF7, ordering consequence)

**Date:** 2026-12-26 · **Status:** answered (pre-registered in 5f63395; verdicts below) · **Programme:** CF7, training stages as monodromy.

## Question

CF7 says that training visits strata of the solution geometry and that stages are ordered by the singular invariants of those strata. Its full monodromy content is out of reach here.

This spike tests the ordering consequence on the exact n = 4 atlas: **during training, the functions a network computes on its plateaus climb in minimal circuit cost**, i.e. in codimension by Spikes 274 and 276. They never step down to a cheaper function after reaching a dearer one.

## Setup

- **Targets.** All 128 cost-3 and 78 cost-4 NPN class representatives of `atlas/table_n4.json`, plus the cost-5 class.
- **Network and training.**
  - MLP 4 → 8 → 1 with tanh hidden units, inputs ±1.
  - Full-batch gradient descent on the full 16-row truth table, MSE to ±1 targets.
  - Small initialisation (weights N(0, 0.05²), zero biases), learning rate 0.05, at most 30,000 steps.
  - 3 seeds per target, 621 runs.
- **Computed function.** The sign of the output on the 16 inputs. Its cost is looked up through its NPN class in the atlas (all 65,536 functions are mapped).
- **Plateau.** A maximal run of identical computed functions lasting ≥ 50 steps.
- **Converged run.** One whose final plateau is the target.
- **Plateau cost sequence.** The costs of the successive plateaus, starting from the first.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H281.1 | Ladder: plateau costs are non-decreasing | In ≥ 90% of converged runs | In < 60% of converged runs |
| H281.2 | Stagewise: training passes through at least one intermediate plateau whose function is neither the first plateau's nor the target | In ≥ 50% of converged runs | In < 20% |

Between the bounds is NEITHER.
- Also reported: the convergence rate; the distribution of the number of plateaus; and, among intermediate plateaus, the fraction whose cost is strictly below the target's.

**What a verdict means.**
- **Both hold:** training is stagewise and climbs the codimension ladder, which is CF7's ordering in a setting with exact costs.
- **H281.1 breaks:** networks routinely visit dearer functions before settling on cheaper ones, and the stratification does not order training.

## Results

`python -m experiments.spike281 run` → `experiments/results/spike281.json`.
- 621 runs; 618 converged.
- The 3 non-converged runs are the cost-5 target's three seeds.

| ID | Verdict | Measured | Bar |
|---|---|---|---|
| H281.1 | **HELD** | plateau costs non-decreasing in 607 of 618 converged runs (98.2%); 98.4% for cost-3 targets, 97.9% for cost-4 | held ≥ 90%, broken < 60% |
| H281.2 | **HELD** | at least one intermediate plateau in 560 of 618 runs (90.6%) | held ≥ 50%, broken < 20% |

Details:
- **Start.** Every run starts on a cost-1 plateau: constant or threshold functions, the linear regime of small initialisation.
- **Common ladders.** (1, 1, 3) in 90 runs, (1, 1, 1, 3) in 70, (1, 3) in 44 and (1, 1, 1, 3, 4) in 35.
- **Plateau counts.** Between 2 and 20 per run. The 1,689 intermediate plateaus include 1,437 (85%) at a cost strictly below the target's.
- **Violations.** All 11 have the form …3, 1, 3…: a brief return to a threshold function, 70–300 steps, before a cost-3 function is reached again.

**What it means.** Gradient descent from small initialisation climbs the codimension ladder in 98% of runs: threshold functions first, then cost-3 functions, then the cost-4 target, and it almost never steps down. This is CF7's ordering consequence with exact costs.

What is not shown:
- that the stages are monodromy, which this spike cannot see;
- that the ladder is more than the familiar simplicity-first dynamics of small initialisation, since no null model was pre-registered.

The stages do have a precise discrete structure: plateau functions with exact circuit costs, at most 20 per run.
