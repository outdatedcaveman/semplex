# Spike 281: do networks climb the codimension ladder during training? (Copy-Frobenius CF7, ordering consequence)

**Date:** 2026-12-26 · **Status:** pre-registered (this commit, before any run) · **Programme:** CF7, training stages as monodromy.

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

(to be filled after the run)
