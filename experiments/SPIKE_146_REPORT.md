# Spike 146: Parity targets at depth 3: does the layer-wise mechanism still account for the nets, and does depth matter?

**Date:** 2026-12-05 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 140 (P264: the layer-wise flow predicts depth-3 nets at 99% of the ceiling on two-unit threshold targets) and Spike 44 (P153: depth adds no Occam pull when two layers can represent the target). **Gaps:** A7 (depth on targets that need it), A3.

## Why this test

Spike 140 used targets that two layers represent with two units. Parity is the classic target where width and depth trade off: k-bit parity needs k threshold units in one hidden layer. This spike asks three things:
- whether the layer-wise flow still predicts depth-3 nets at their seed ceiling on parity targets;
- whether depth is *specific*, i.e. whether the depth-3 flow predicts depth-3 nets better than the two-layer flow does;
- whether depth-2 and depth-3 nets complete these tasks differently at all.

## Design

- **Tasks.** n = 6. Targets are the parity of k of the 6 inputs, k ∈ {3, 4, 5}, with 34 tasks per k (102 in all). Each task draws a uniform k-subset and a uniform seen set of 48 of the 64 inputs, seed 14,600. Both labels must be present among the seen inputs.
- **Nets.**
  - Depth 3: `spike140.train_nets` (tanh, widths 8–8, AdamW lr 0.03, wd 0.03, 3,000 steps), 10 seeds, seed 14,610.
  - Depth 2: `spike36.train` (tanh, width 8, same recipe), 10 seeds, seed 14,620.
- **Flows.**
  - `flow3`: `spike140.run_flow` (layer-wise, inner layer free).
  - `flow2`: `spike132.run_model` (two-layer reduced flow).
  - Both use 5 seeds, seed 14,650.
- **Measures.**
  - Agreement of each net family with each flow's majority on held-out inputs.
  - Each family's seed ceiling (Spike 133's procedure; tasks need ≥ 6 fitted nets of the family).
  - `cross`: the agreement between the depth-2 and depth-3 net majorities.
  - Fit rates.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H146.1 | The layer-wise flow accounts for depth-3 nets on parity | agree(nets3, flow3) / ceiling3 ≥ 0.98 | ≤ 0.93 |
| H146.2 | Depth is specific: the depth-3 flow predicts depth-3 nets better than the two-layer flow | agree(nets3, flow3) − agree(nets3, flow2) ≥ +0.02 | ≤ 0 |
| H146.3 | Depth-2 and depth-3 nets complete parity tasks differently | `cross` ≤ 0.90 | ≥ 0.97 |

Anything else is *neither*. **Guards.**
- If `cross` ≥ 0.97, H146.2 gets NO VERDICT: there is no difference to explain.
- If fewer than 50 tasks have ≥ 6 fitted depth-3 nets, H146.1 and H146.2 get NO VERDICT.

**Pre-stated reading.**
- **All held:** on targets where depth changes the solution, the mechanism tracks depth. The layer-wise flow is then the account of A7's depth effects.
- **H146.3 broken:** on these parity tasks depth does not change what nets do, which extends P153.
- **H146.1 broken:** the layer-wise mechanism is specific to targets two layers already represent.

## Commands

```
python -m experiments.spike146 run
python -m experiments.spike146 analyse
```

## Results

(to be filled after the run)
