# Spike 112: Does Spike 108's circuit asymmetry survive control for the recipient's own margin?

**Date:** 2026-12-03 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 108 (P232: on disagreement inputs, donor answers that agree with the minimum circuit transfer more easily, median +0.14). **Gap:** A9/A11.

## Why

A confound: where the donor's answer is the circuit's, the recipient may already be close to that answer by its own logit margin. That alone would make it easier to flip.

## Design

- Spike 108's nets and maps are recomputed (same code and seeds; numpy training is deterministic).
- For each disagreement point, record:
  - whether the donor's answer is the circuit's;
  - whether rotation transfer succeeded;
  - the recipient's own logit signed toward the donor's answer (`toward`, < 0).
- Points are pooled over the four pair types and stratified into 4 quartile bins of `toward`.
- Statistic: the Mantel–Haenszel-weighted mean, within bins, of [success | circuit answer] − [success | other answer].
- Also reported: the logistic coefficients of success on (circuit answer, toward), and the median margin difference (the size of the confound).

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H112.1 | The circuit asymmetry survives margin control | stratified difference ≥ +0.07 | ≤ 0 |

Between the two bars it is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
