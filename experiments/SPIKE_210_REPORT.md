# Spike 210: Do trained nets sample a Gibbs law over their own description cost (one law, many dictionaries)?

**Date:** 2026-12-10 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 139 (P262: at n = 4, 87% of nets' completions are minimum-cost), Spike 155 (P282: the path-norm argmin caps at 76%), Spike 145/149 (P269/P276: lazy nets are their kernel). **Theory:** `research/UNIFIED_THEORY.md` §4 items 1–2. **Gaps:** E2 (unification), A3/A4.

## Why this test

The unified law says nets complete unseen inputs by sampling P(f) ∝ exp(−β·C(f) − κ·K(f)). In this formula:
- C is the circuit cost (the rich dictionary);
- K is the distance from the kernel's completion (the lazy dictionary, where the dynamics starts);
- β and κ are properties of the learner, not of the task.

The rival readings make sharper claims:
- **consensus / argmin:** completions are uniform over the minimum-cost set;
- **uniform:** completions are uniform over all consistent completions.

The test needs exact costs for every candidate completion. Only n = 4 has them, from the exhaustive atlas.

## Design

- **Data.** Spike 139's runs, with no new training:
  - 200 tasks at n = 4: 100 targets of cost 3 and 100 of cost 4;
  - 12 of 16 inputs seen, so each task has 16 consistent completions;
  - 10 fitted-or-not tanh nets per task (only fitted nets are used);
  - 5 reduced-flow runs at 300 steps.
- **Cost C(f).** The exact minimum threshold-circuit cost from `cerp.atlas.build_all(4)[4].hi`.
- **Kernel term K(f).** The Hamming distance on the 4 unseen inputs between f and the kernel completion. The kernel completion is the sign of kernel ridge regression (ridge 10⁻⁶) on the 12 seen ±1 labels, using the erf NNGP kernel (the infinite-width kernel of erf ≈ tanh units on inputs [x; 1] with weight variance 1/(n+1)) plus a linear term xᵀy.
- **Models**, each a distribution over the 16 completions:
  - **M0 uniform**;
  - **M1 minimum-cost**: uniform over the minimum-cost completions, with an ε floor elsewhere (ε fitted);
  - **M2 Gibbs-cost**: P ∝ exp(−β·C);
  - **M4 Gibbs-cost + kernel**: P ∝ exp(−β·C − κ·K).
- **Fitting.** Parameters are fitted by maximum likelihood on the even-indexed tasks and evaluated on the odd-indexed tasks, and vice versa. The two directions are averaged.
- **Metric.** The mean held-out log-likelihood per net run (nats).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H210.1 | Graded law: a single β beats argmin and uniform | M2 − max(M1, M0) ≥ 0.10 nats/run | M2 ≤ M1 |
| H210.2 | Kernel and Occam are one energy: the kernel term adds information even in the rich regime | M4 − M2 ≥ 0.05 nats/run | M4 − M2 ≤ 0.01 |
| H210.3 | β is a property of the learner, not the task | β fitted (M2) on cost-3 tasks and on cost-4 tasks differ by ≤ 25% of their mean | they differ by > 50% |
| H210.4 | The same law describes the flow: M4 with parameters fitted on nets, evaluated on flow-300 completions, is within 0.10 nats/run of M4 fitted on the flow itself | gap ≤ 0.10 | gap > 0.25 |

Anything between the two bounds is NEITHER.

## Commands

```
python -m experiments.spike210 run
python -m experiments.spike210 analyse
```
