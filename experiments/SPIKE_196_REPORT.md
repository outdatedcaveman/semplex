# Spike 196: Flow-driven active learning: let the theory choose which labels to collect

**Date:** 2026-12-07 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 185 and 192 (P316, P324: the reduced flow predicts trained nets' completions prospectively) and four failed attempts to use the theory as a training loss or selector (P312, P318, P323, P325). **Front:** applications, F2. **Gaps:** F2.

## Why this test

The theory's strength is foresight. Before training, the flow says what nets will output on unlabelled inputs, and how *settled* each output is: whether independent flow runs agree. Labels are most valuable where the outcome is unsettled. So the theory gives an acquisition rule: query the inputs where the flow runs disagree most. This is query-by-committee, with the committee being the theory's own simulator instead of trained models.

The comparison is with the standard cheap rule, kernel uncertainty (query the smallest |kernel margin|), and with random queries.

## Design

- **Tasks.** Spike 36's n = 6 cost-3 targets 230–289 (60 tasks), with the true function f known.
- **Start set.** 24 of the 64 inputs labelled (random, seed 19,600).
- **Budget.** 8 more labels, chosen in one batch by:
  - *random:* uniform from the unlabelled pool;
  - *uncertainty:* the 8 pool inputs with the smallest |analytic tanh-NTK ridge margin|;
  - *flow:* the 8 pool inputs with the highest entropy of the flow's completion across 9 runs (Adam-scaled per-run flow, width 8, seed 19,610 + i), with ties broken by the smallest |kernel margin|.
- **Evaluation.**
  - Train 10 tanh width-8 nets per task on the 32 labelled inputs (Spike 36's recipe, one shared seed 19,650).
  - Score accuracy against the true f on the remaining 32 inputs, over fitted nets.
  - Per-task accuracy is averaged over tasks where every strategy has fitted nets.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H196.1 | Flow-chosen labels improve generalisation over random | mean acc(flow) − acc(random) ≥ +0.02 | ≤ 0 |
| H196.2 | …and over kernel-uncertainty sampling | mean acc(flow) − acc(uncertainty) ≥ +0.01 | ≤ 0 |

Anything else is *neither*.

**Pre-stated reading.**
- **Both held:** the theory's foresight is a practical data-efficiency tool, and F2 gets its first positive.
- **H196.2 broken:** the flow's uncertainty adds nothing over the kernel's.

## Commands

```
python -m experiments.spike196 run
python -m experiments.spike196 analyse
```
