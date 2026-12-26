# Spike 139: Does the mechanism select minimum-cost completions? An exhaustive check at n = 4

**Date:** 2026-12-05 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 132–137 (P255–P261: the reduced flow predicts trained nets at the seed ceiling). **Gaps:** A3, E2. E2 asks for the Occam pull to be *derived* from the dynamics.

## Why this test

The reduced flow reproduces nets. The theory's claim (C19′/C23) is that nets complete partial functions toward the minimum-cost circuit. The step from mechanism to law is the statement "the flow's completions are minimum-cost". At n = 4 the exact minimum circuit cost of **every** Boolean function is known (`cerp.atlas.build_all(4)`: 1, 3, 4 or 5 neurons). So for each partial function, every one of its 2⁴ = 16 completions can be scored exactly, with no circuit sampling. This spike asks whether the flow selects minimum-cost completions, how its rate compares with trained nets, and whether the selected completion is a stable end state of the flow (a function-level fixed point) or a transient.

## Design

- **Tasks.** 100 target functions of cost 3 (two hidden threshold units) and 100 of cost 4, drawn uniformly without replacement from the atlas, seed 13,900. For each, 12 of the 16 inputs are seen (uniform, seed 13,901 + index), so each task has 16 consistent completions.
- **Cost of a completion.** The exact `hi` from the atlas. `m*` is the minimum over the 16 completions. The **baseline** is the share of completions with cost `m*`, the rate of a learner that picks a consistent completion at random.
- **Learners.**
  - **Nets:** `spike36.train(4, …)`, tanh, width 8, AdamW lr 0.03, wd 0.03, 3,000 steps, 10 seeds, seed 13,910.
  - **Flow:** the reduced model (Spike 132) at n = 4, width 8, 5 seeds, η = 0.05, readout refit every 10 steps, seed 13,920. The completion is recorded at 300 steps (as in every earlier spike) and, continuing the same run, at 3,000 steps.
- **Measures.**
  - `occ_X`: for each learner, the share of fitted runs whose completion has cost `m*`.
  - `excess_X`: mean excess cost over `m*`.
  - `stable`: the share of flow runs, fitted at both times, whose 300-step completion equals their 3,000-step completion.
  - `agree`: agreement of the flow majority with nets on held-out inputs (exploratory).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H139.1 | The flow selects minimum-cost completions | `occ_flow300` ≥ baseline + 0.30 | ≤ baseline + 0.05 |
| H139.2 | The flow accounts for the nets' Occam rate | \|`occ_flow300` − `occ_nets`\| ≤ 0.05 | ≥ 0.15 |
| H139.3 | The selected completion is a fixed point, not a transient | `stable` ≥ 0.95 | < 0.80 |

Anything else is *neither*.

**Pre-stated reading.**
- **All held:** at n = 4, exhaustively, the mechanism's end states are minimum-cost completions at the nets' rate. That is the mechanism-to-law link E2 asks for, verified exhaustively rather than derived.
- **H139.1 held, H139.2 broken:** the flow is Occam-biased but not at the nets' rate, so something in the nets' dynamics is missing.
- **H139.3 broken:** the completion drifts with longer flow, so "the completion the flow selects" depends on stopping time, and a fixed-point theorem would be the wrong form.

## Commands

```
python -m experiments.spike139 run
python -m experiments.spike139 analyse
```

## Results

`experiments/results/spike139.json`; raw outputs in `spike139_raw/runs.json`. 200 tasks (100 of cost 3, 100 of cost 4). Every net and every flow run fit (fit rate 1.0).

| learner | share of runs at minimum cost | mean excess cost |
|---|---|---|
| random consistent completion (baseline) | 0.542 | — |
| trained nets | 0.883 | 0.117 |
| flow, 300 steps | **0.872** | 0.128 |
| flow, 3,000 steps | 0.875 | 0.125 |

- `stable` (the 300-step completion equals the 3,000-step completion): **0.971**.
- Agreement of the flow majority with nets on held-out inputs: 0.889 (exploratory).

**Exploratory split by target cost:**

| target cost | baseline | flow | nets |
|---|---|---|---|
| 3 | 0.592 | 0.926 | 0.929 |
| 4 | 0.492 | 0.818 | 0.837 |

### Verdicts

- **H139.1 HELD.** The flow picks a minimum-cost completion in 87.2% of runs, against 54.2% for a random consistent completion (+0.330; bar +0.30, so it clears narrowly).
- **H139.2 HELD.** Nets do so in 88.3%; the gap is 0.011 (bar 0.05).
- **H139.3 HELD.** 97.1% of flow runs keep their completion from step 300 to step 3,000 (bar 95%).

### What this means

- Exhaustively at n = 4, with exact circuit costs and no circuit sampling, the mechanism's end states are minimum-cost completions at the same rate as trained nets. The rate is matched within about one point overall and within two points at each target cost. This is the mechanism-to-law link gap E2 asks for, verified exhaustively at n = 4 rather than derived.
- The selected completion is a near-fixed point of the function-level flow. Continuing the flow tenfold changes it in only 3% of runs. A derivation should therefore target the flow's stable completions, not a stopping time.
- Neither the flow nor the nets are perfectly Occam: both miss the minimum in about 12% of runs, more often for cost-4 targets. Where they miss, they miss *together*, which fits the earlier finding that the circuit majority is an approximation to the flow (P255).
- **Limits.** n = 4, width 8, tanh. Costs are from the exact atlas, with neuron counts 1, 3, 4 and 5.
