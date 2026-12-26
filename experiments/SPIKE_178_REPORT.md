# Spike 178: What the hidden layer represents: a pre-registered dose–response of effective hyperplanes (gap A9)

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 102 (P226: fitted width-8 ReLU nets keep a median of 6 effective units against a minimum of 2), Spike 142 (P265: compressed nets use minimal-determining-set units; with spare width about 30% fold) and Spike 152 (P280: weight norm predicts completions). **Gap A9** (E2) closes when there is a "pre-registered dose–response: the effective number of hyperplanes is predicted within ±1 from weight decay and width on fresh targets, or shown not to depend on them".

## Design

- **Tasks.** `spike36.tasks(6)` with a minimum circuit (two hidden units).
  - First 150 tasks: **fit set**.
  - Remaining tasks: **fresh set**, never used to fit.
- **Nets.** tanh, AdamW lr 0.03·√(8/m), out-scale 0.5·√(8/m), 3,000 steps, 5 seeds, seed 17,800 + cell index.
  - Width m ∈ {8, 32}.
  - Weight decay wd ∈ {0, 0.003, 0.03, 0.3}.
  - That gives 8 cells.
- **Effective hyperplanes** (fitted nets only):
  - a unit is active if a_j = |w₂ⱼ|·‖(w₁ⱼ, b₁ⱼ)‖ ≥ 0.1·maxⱼ aⱼ and its pre-activation sign is not constant over the 64 inputs;
  - each active unit is reduced to its sign pattern over the 64 inputs, up to complement;
  - E is the number of *distinct* patterns.
- **Law (stated form, fitted on the fit set only).** E = a + b·log₂(m) + c·log₁₀(wd + 0.001), fitted by least squares on the 8 fit-set cell means. It predicts the 8 fresh-set cell means.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H178.1 | The effective number of hyperplanes is predicted within ±1 on fresh targets (A9's criterion) | all 8 fresh-set cell means within ±1 of the law | ≥ 3 cells off by more than 2 |
| H178.2 | Weight decay pulls the layer toward the minimum circuit | at both widths, mean E decreases monotonically over the 4 wd levels (fresh set) | E increases from wd 0 to 0.3 at either width |
| H178.3 | Strong weight decay reaches the minimum | width 8, wd 0.3: median E ≤ 3 (minimum: 2) | ≥ 5 |

Anything else is *neither*. Fit rates are reported. A cell with fit < 0.5 is excluded from H178.1 and noted.

## Commands

```
python -m experiments.spike178 run
python -m experiments.spike178 analyse
```

## Results

(to be filled after the run)
