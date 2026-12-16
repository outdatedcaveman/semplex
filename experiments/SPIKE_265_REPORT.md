# Spike 265: Prospective alignment: predicting which architecture generalises from the structure of the target

**Date:** 2026-12-16 · **Status:** pre-registered (this commit, before any task generation or training) · **Follows:** Spike 264 (P392), a reanalysis: transformers beat MLPs where the truth is cheaper under total variation than under the path norm, and each law predicts its own architecture's per-task accuracy. **Claim IDs** for this session start at P404 (Codex used P393–P403).

## Design

- **Task generation (numpy seed 26_500).** Random n = 4 functions f with 6–10 ones; 12 seen and 4 held cells. Compute the 16 candidate completions, their TV (cube edge cut) and their PN (Spike 155's tanh-dictionary LP, 2,000 directions).
  - **LOCAL family:** the true completion is the unique TV minimum and ranks 4th or worse under PN.
  - **CIRCUIT family:** the true completion is the unique PN minimum and ranks 4th or worse under TV.
  - Sampling continues until each family has 50 tasks.
- **Learners:**
  - MLP: Spike 224's recipe (width 32, GD lr 0.3, centred output, logistic, 4,000 steps), 10 seeds, numpy seed 26_501.
  - Transformer: Spike 228's recipe (Adam 3·10⁻³, 1,500 steps), 5 seeds, torch seed 26_502.
- **Measure:** mean held-out accuracy (agreement with f on the held cells) over fitted runs, per family and architecture.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H265.1 | Alignment interaction | [acc_TF − acc_MLP](LOCAL) − [acc_TF − acc_MLP](CIRCUIT) ≥ 0.15 | ≤ 0 |
| H265.2 | Each architecture wins its own family | acc_TF − acc_MLP ≥ 0.05 on LOCAL **and** acc_MLP − acc_TF ≥ 0.05 on CIRCUIT | Either sign is reversed |

Anything between the bounds is NEITHER.

**Guard:** if either architecture fits fewer than 80% of runs, both verdicts are NO VERDICT.

## Pre-run change (before any task was generated or learner trained)

The first task-generation run hit its 40-minute limit without saving: path-norm LPs with the 2,000-direction dictionary were too slow. Task classification now uses Spike 155's dictionary with 500 directions × 4 scales (2,000 atoms). No criterion changed.

## Second pre-run change (still before any learner run)

After 400 tries the LOCAL family (truth = unique TV minimum and PN rank ≥ 4) had no tasks and CIRCUIT had 4. At n = 4 the two costs are strongly correlated, so the strict families are almost empty. The criteria are relaxed to "unique minimum under one cost and not the minimum under the other" (rank ≥ 2 under the other cost). Generation stops at 50 per family or 20,000 tries. Added guard: if either family has fewer than 20 tasks, both verdicts are NO VERDICT. The family sizes and the number of tries are reported.
