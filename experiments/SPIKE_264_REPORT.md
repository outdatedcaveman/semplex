# Spike 264: The alignment principle: does an architecture generalise where the truth is cheap under its own energy?

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any analysis) · **Follows:**
- Brill, Rahman & Greenspan, "Interpretability needs a model of natural data structure" (LessWrong, 10 Dec 2026): natural data has local, compositional, sparse, taxonomic and computable structure.
- Our selection law: the learner side, P(f) ∝ exp(−β·E_A(f)).

**Prediction (alignment):** held-out accuracy is high where the true function is cheap under the learner's energy. Transformers (energy: sensitivity / TV) should beat MLPs (energy: path norm) on exactly the tasks where the truth ranks better under TV than under PN.

## Design

This is a reanalysis.

- **Tasks.** The first 100 of Spike 139's tasks: true functions of minimum circuit cost 3 or 4, with 12 seen and 4 held cells.
- **Completions.** Transformer: Spike 228 (5 seeds). MLP: Spike 139's nets (10 seeds).
- **Per task:**
  - acc_A: mean agreement with the true held labels over fitted runs, for each architecture A;
  - rank_TV and rank_PN: the rank of the true completion among the 16 candidates under TV and under PN (1 = cheapest; ties averaged).
- **Law-predicted accuracy.** pred_A = the expected agreement with the truth under the fitted law: TV law for transformers, PN law for MLPs, β fitted on all tasks.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H264.1 | Alignment: transformers win where the truth is cheaper under TV than under PN | Spearman ρ(acc_TF − acc_MLP, rank_PN − rank_TV) ≥ 0.30 | ≤ 0 |
| H264.2 | Each architecture's own law predicts its per-task accuracy | Spearman ρ(pred_A, acc_A) ≥ 0.50 for both architectures | < 0.20 for either |

Anything between the bounds is NEITHER.

**Reported, without a verdict:** mean accuracy of each architecture on these circuit-structured tasks.
