# Spike 107: Does the Fisher razor predict which seeds land on the minimum circuit?

**Date:** 2026-12-03 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 50 (seeds split where circuits split) and Spike 102. **Gaps:** A3 and A4 (the counting rule). **Source:** Sun & Nielsen, *A Geometric Modeling of Occam's Razor in Deep Learning*, arXiv:1905.11027, eq. (18).

## Design

- **Nets.** The first 150 cost-3 Spike 36 tasks, 10 seeds, the Spike 36 recipe, seed 10,700.
- **Razor.** For each fitted net:
  - J is the Gauss–Newton Fisher of the logistic model on the N = 48 seen inputs, over all 65 parameters.
  - Razor complexity = ½ Σᵢ log(σ N λᵢ + 1), with σ = 0.25 (the initialisation variance).
- **Occam agreement.** Each net's agreement with the minimum-circuit majority on held-out inputs (ties go to the kernel).

**Amendment before any run (2026-12-03).** A smoke test showed that on fitted nets p(1 − p) ≈ 0 on the seen inputs, so the Fisher term mostly measures confidence (the margin). The pre-registered razor stays as defined. A confidence-free variant is logged as exploratory, without a verdict: the same formula with the weight fixed at 1/4, i.e. the empirical NTK Gram.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H107.1 | Within a task, seeds with a smaller razor agree more with the minimum circuit | median over tasks of Spearman(razor, Occam agreement) ≤ −0.2 | ≥ 0 |
| H107.2 | The same holds pooled over within-task ranks | Spearman ≤ −0.15 | ≥ 0 |

Only tasks with ≥ 5 fitted seeds and non-constant agreement are scored. Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
