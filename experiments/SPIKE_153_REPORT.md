# Spike 153: Does the mechanism predict individual seeds? The flow started from each net's own initialisation

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 132–137 (P255–P261: the task-level flow majority predicts nets at the seed ceiling) and Spike 149 (P276: the flow-vs-kernel comparison was asymmetric, with a per-net kernel against a task-level flow). **Gaps:** A3, A4 (one predictor of the net's outputs), E1.

## Why this test

Every test so far compared each net with the *majority* of independent flow runs. That caps the flow at the seed ceiling by construction: it cannot know which way an individual seed breaks a tie.

If the flow is the mechanism, then started from a net's **own** initial first-layer weights it should predict *that* net, including where the net departs from the other seeds. That would exceed the seed ceiling, which no task-level predictor (circuit, kernel or majority) can do.

The same seed matching also makes the comparison with the per-net linearisation in Spike 149 fair.

## Design

- **Part A: AdamW nets (n = 6, width 8, tanh).**
  - Spike 36's 3,000 nets (`nets_n6_tanh.json`: 300 tasks × 10 seeds).
  - Their initial first-layer weights are rebuilt exactly: `default_rng(3,720)`, W₁ ~ N(0, 0.5²) of shape (3000, 8, 6), then b₁ of shape (3000, 8), in float32 as in `spike36.train`.
  - The reduced flow (Spike 132, unchanged: 300 steps, η = 0.05, exact readout every 10 steps) is run from each net's own [W₁, b₁].
- **Part B: GD nets (n = 6, width 32).**
  - Spike 145/149's α = 1 and α = 3 nets (`spike145.train`, seeds 14,500 + chunk offset).
  - Their initial [W₁, b₁] are rebuilt the same way, and the width-32 flow (Spike 137's `run_model` logic) is run from each.
- **Measures** (held-out inputs, fitted nets, tasks with ≥ 6 fitted nets):
  - `matched`: agreement of net j with the flow started from net j's initialisation;
  - `unmatched`: agreement of net j with the flow started from net j′'s initialisation, j′ = (j + 1) mod 10 on the same task;
  - `ceiling`: net j against the majority of 5 other nets (Spike 133);
  - `dissent`: on inputs where net j disagrees with the majority of the other 9 nets, the share where the matched flow agrees with net j.
  - Part B also reports `lin`, net j against its own linearisation (Spike 145/149 raw).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H153.1 | The seed-matched flow predicts individual AdamW nets beyond the seed ceiling | Part A `matched` ≥ `ceiling` + 0.01 | `matched` ≤ `unmatched` |
| H153.2 | It predicts the seed's dissent | Part A `dissent` ≥ 0.50 | ≤ 0.30 |
| H153.3 | With seed matching, the flow holds its own against the linearisation at α = 3 (GD) | Part B at α = 3, `matched` ≥ `lin` − 0.01 | `lin` − `matched` ≥ 0.03 |

Anything else is *neither*. Part B at α = 1 is reported alongside.

**Pre-stated reading.**
- **H153.1–2 held:** the mechanism is not only a task-level law. Given the initialisation it predicts the individual network, which is a much stronger claim than any circuit or kernel predictor can make. Seed variation is then deterministic flow from different starts, not noise.
- **H153.1 broken:** individual seeds' choices are set by details the flow does not track (Adam's moments, the co-trained readout, weight decay). The flow is then a law for the *distribution* of nets, not for each net.
- **H153.3 broken:** even seed-matched, the kernel wins at α = 3, and Spike 149's early crossover stands.

## Commands

```
python -m experiments.spike153 run
python -m experiments.spike153 analyse
```

## Results

`experiments/results/spike153.json`; raw outputs in `spike153_raw/` (flows started from 3,000 + 3,000 + 3,000 nets' own initialisations).

| part | matched | unmatched | seed ceiling | dissent | own linearisation |
|---|---|---|---|---|---|
| A: AdamW, width 8 | 0.933 | 0.932 | 0.944 | 0.347 | — |
| B: GD α = 1, width 32 | 0.932 | 0.930 | 0.954 | 0.387 | 0.906 |
| B: GD α = 3, width 32 | 0.891 | 0.889 | 0.931 | 0.400 | **0.941** |

`dissent` is measured over 1,456 / 1,454 / 1,900 nets with at least one dissenting input.

### Verdicts

- **H153.1 NEITHER.** Started from a net's own initialisation, the flow predicts that net at 0.933. That is barely above a flow started from another seed (0.932) and below the seed ceiling (0.944). Bar: ceiling + 0.01; broken if ≤ unmatched, which it misses by 0.001.
- **H153.2 NEITHER.** Where a net dissents from the other seeds, the matched flow sides with it 34.7% of the time (bars 0.50 and 0.30).
- **H153.3 BROKEN.** At α = 3 under GD the net's own linearisation still wins, 0.941 against 0.891 for the seed-matched flow.

### What this means

- **The flow is a law of the *distribution* of trained nets, not of each net.** Knowing a net's initial first-layer weights does not let the flow predict that net's idiosyncratic choices. Matched and unmatched flows are equally good, and on dissenting inputs the matched flow is closer to the majority than to the seed. What makes an individual AdamW seed break ties lies in details the flow abstracts away: Adam's moment state, the co-trained readout and its initialisation, and weight decay.
- **In the lazy regime the opposite holds.** The per-net linearisation predicts individual seeds above the seed ceiling (0.941 vs 0.931 at α = 3), because lazy training is deterministic given the initialisation. So the two regimes differ in kind, not only in which account is closer:
  - lazy nets are individually predictable from their initial kernel;
  - feature-learning nets are predictable only as a distribution.
- **Spike 149's early crossover stands** with a seed-matched comparison.
- **Limits.** The flow's readout is refit exactly and its readout initialisation is not matched. A flow that also tracks the net's readout initialisation and Adam's state would be the next, closer, simulation.
