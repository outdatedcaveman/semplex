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

`experiments/results/spike112.json`: 902 disagreement points over the four pair types (Spike 108's nets, recomputed).

| margin bin (recipient's own logit toward the donor's answer) | mean | n circuit | n other | success difference |
|---|---|---|---|---|
| 1 | -7.69 | 74 | 152 | +0.171 |
| 2 | -3.38 | 106 | 119 | +0.107 |
| 3 | -1.77 | 129 | 96 | +0.095 |
| 4 | -0.53 | 145 | 81 | +0.143 |

- Raw difference: +0.152. Margin-stratified (Mantel–Haenszel weights): **+0.128**.
- Logistic regression: circuit coefficient +0.62, margin coefficient +0.08 per logit unit.
- The confound is real but small: at circuit points the recipient's own margin is 1.32 logit units closer to the donor's answer.

**Verdict.** H112.1 HELD: +0.128, positive in all four bins.

**Reading.** The circuit asymmetry of P232 is not the recipients' own margins: within every margin band, answers that agree with the minimum circuit transfer 10–17 points more often. The geometry shared across nets carries the circuit's answers preferentially, beyond how close each recipient already was.
