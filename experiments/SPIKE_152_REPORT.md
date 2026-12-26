# Spike 152: What does the flow optimise? A speed prior against circuit cost, weight norm and kernel norm, exhaustively at n = 4

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 139–151. Four theorem forms are refuted at n = 4 (P267, P268, P272, P273); circuit cost is a correlate of the flow's choice (87%), not its objective. **Gaps:** A3, E2.

## Why this test

If circuit cost is not the objective, what is? At n = 4 every task has exactly 16 completions, so candidate objectives can be scored exhaustively and compared on which completion the flow actually picks.

The boldest candidate is a **speed prior**: the flow picks the completion it would learn *fastest* if it saw all 16 labels. Concretely, from *its own initialisation*, the completion whose full-data loss falls fastest. This is mechanistic and per-run: it predicts each run's choice, not just the task majority. It would also explain why the misses sit where a linear trend conflicts with the cheapest circuit (P273). The flow starts on the linear (Chow) direction, so completions consistent with that direction are learned faster.

## Design

- **Tasks and runs.** Spike 139's 200 tasks and its 1,000 flow runs (5 per task), and its trained nets (10 per task).
- **Objectives**, each scored for all 16 completions g of a task:
  - **O1 circuit cost:** exact `hi[g]` (lower preferred).
  - **O2 speed prior (per run):** for flow run (task i, seed j), rebuild that run's initial weights exactly (Spike 139's generator, seed 13,920). Run the reduced flow (Spike 139's flow, unchanged) on the **full** completion g, with all 16 inputs as targets, for 30 steps. Score: the mean logistic loss over the 16 inputs at step 30 (lower = learned faster).
  - **O3 weight norm (per task):** train width-8 tanh nets (AdamW lr 0.03, wd 0.03, 3,000 steps, the Spike 36 recipe) on the full completion g; 3 seeds, seed 15,200. Score: the mean final ‖W₁‖² + ‖b₁‖² + ‖W₂‖² over fitted seeds (lower preferred; unfitted completions score +∞).
  - **O4 kernel norm (per task):** yᵀ(K + 1e-6 · tr K / 16 · I)⁻¹y with y = ±g and K = `spike36.ntk(4, "tanh")`.
- **Prediction.** Each objective's argmin among the 16 completions. Ties share credit 1/|argmin| when the actual completion is among them.
- **Accuracy:**
  - **O2:** against each flow run's own completion (per run);
  - **O1, O3, O4:** against each flow run's completion, and against the nets' modal completion per task.
- **Linear-conflict tasks:** the 11 tasks of Spike 151.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H152.1 | The flow picks what it learns fastest from its own start (speed prior) | O2 accuracy per run ≥ 0.80 | ≤ 0.50 |
| H152.2 | The speed prior explains the conflict-task misses | on linear-conflict tasks, O2 accuracy − O1 accuracy ≥ +0.30 | ≤ 0 |
| H152.3 | Weight norm predicts the nets' choice better than circuit cost | O3 accuracy (nets' mode) ≥ O1 accuracy + 0.03 | < O1 accuracy |

Anything else is *neither*. O4 is exploratory.

**Pre-stated reading.**
- **H152.1–2 held:** the flow is a speed prior. It completes toward what is fastest to learn from its own initial features. Circuit cost is a proxy that agrees with learning speed except where the linear start and the cheapest circuit conflict. That would give a derivation target with a clear form: a learning-speed functional.
- **H152.1 broken:** learning speed on full data does not determine the choice. The choice depends on the *partial*-data dynamics (which cells are unseen), not on any property of the completion alone.

## Commands

```
python -m experiments.spike152 run
python -m experiments.spike152 analyse
```

## Results

`experiments/results/spike152.json`; raw outputs in `spike152_raw/` (speed losses for 16,000 flows; final weight norms for 9,600 nets).

| objective | accuracy vs each flow run | accuracy vs nets' modal completion |
|---|---|---|
| O1 circuit cost (tie credit) | 0.155 | 0.156 |
| O2 speed prior (own init, 30 steps on full data) | 0.379 | — |
| **O3 weight norm of a fitted width-8 net** | **0.619** | **0.665** |
| O4 kernel (NTK) norm | 0.285 | 0.275 |

On the 55 runs of the 11 linear-conflict tasks: O1 0.048, O2 0.127.

O1's low accuracy reflects ties. Most tasks have several minimum-cost completions, and cost cannot say which one a run picks (P262's 87% counts any minimum-cost completion).

### Verdicts

- **H152.1 BROKEN.** The speed prior predicts each run's completion only 37.9% of the time (bar ≥ 0.80, broken ≤ 0.50).
- **H152.2 NEITHER.** On conflict tasks the speed prior beats cost by +0.079 (bar +0.30).
- **H152.3 HELD.** The weight norm of a fitted width-8 net predicts the nets' modal completion 66.5% of the time, against 15.6% for circuit cost (+0.509, bar +0.03).

### What this means

- **The flow is not a speed prior.** Which completion is learned fastest from a run's own start, given all labels, does not determine that run's choice (38%). The choice is made by the partial-data dynamics.
- **Weight norm is the best objective found.** Among the 16 completions, the one that a width-8 tanh net can fit with the smallest weight norm (under AdamW with weight decay) is the nets' choice two times in three. That is 4× better than circuit cost at resolving ties, and well above the kernel norm (28%). This fits the minimum-norm reading of implicit bias, and it refines the Occam picture:
  - minimum circuit cost picks the right *class* of completions 87% of the time (P262);
  - minimum weight norm picks the right *member* two times in three.
- **Not a full objective yet.** One run in three still differs from the norm minimiser. The norm here is measured with weight decay on the full data, which is itself a proxy.
- **Limits.** n = 4, width 8; norms from 3 seeds per completion.
