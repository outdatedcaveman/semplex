# Spike 347: gated MLPs at scale against feature-selection baselines

**Date:** 2026-12-28 · **Status:** answered (HELD ×5) · **Follows:** Spike 345 (P527); Propositions 19 and 21 in `research/RAZOR_LAW.md`.

## Question

Spike 345 found that input gates make trained MLPs ignore 300 noise features on two datasets. Here: four datasets, 1000 noise features, and standard baselines. The razor law makes a prediction that separates it from "gates are just group lasso".
- At its optimum, one gate with weight decay λ is exactly a group-lasso MLP with strength 2λ on the input columns. So gate1 ≈ group lasso.
- Two gates are a depth-3 diagonal factorisation: a heavier effective tail, hence a weaker razor against irrelevant inputs and a stronger bias toward input-sparse functions. So gate2 should beat group lasso at high noise.

## Design

- Datasets:
  - breast-cancer (n_train 100);
  - digits 3 vs 8 (100);
  - wine, class 0 against the rest (60);
  - synthetic `make_classification`: 20 base features (6 informative, 4 redundant), n = 1000, n_train 150.
- u ∈ {0, 1000} N(0,1) noise features; 4 splits; 1 initialisation per neural model. Reduced from 5 splits × 2 initialisations with u ∈ {0, 300, 1000} after a timing check (up to 80 s per run at u = 1000), before any test run.
- Models:
  - Spike 345's dense, dense2, gate1 and gate2 (identical training);
  - grouplasso: a dense MLP with a proximal group soft-threshold on the first-layer columns, strength 2·10⁻³;
  - L1-logistic regression (`LogisticRegressionCV` with `l1_ratios=(1,)`, saga, 6 strengths, 3-fold, scored on accuracy);
  - random forest (300 trees).
- *Code fix before any result (recorded).* The first launch (commit e136635) crashed at its first L1-logistic fit, before any accuracy was computed: scikit-learn 1.10 removed the `penalty` argument of `LogisticRegressionCV`. The call was changed to the l1_ratios API. As a sanity check, on breast-cancer at u = 1000 it fits in 4 s and keeps 8 non-zero coefficients. Nothing else changed.
- *Sanity check before registration:* data shapes; group lasso at u = 1000 zeroes about a quarter of the columns in one run (750 of 1020 non-zero).

## Hypotheses (u = 1000)

| ID | Hypothesis | Held if | Broken otherwise |
|---|---|---|---|
| H347.1 | gate2 beats the dense MLP everywhere | mean accuracy gate2 > dense on all 4 datasets | |
| H347.2 | gate2 matches standard feature-selection baselines | dataset-averaged accuracy gate2 ≥ L1-logistic and ≥ random forest | |
| H347.3 | dense depth does nothing | \|avg acc(dense2) − avg acc(dense)\| ≤ 0.02 | |
| H347.4 | depth beyond group lasso (the razor law's prediction) | avg acc gate2 > grouplasso | |
| H347.5 | gate1 ≈ its convex equivalent | \|avg acc(gate1) − avg acc(grouplasso)\| ≤ 0.02 | |

## Results

- **Run.** 2026-12-30, from the registered code (e136635 + the API fix e902ded). A first launch was killed by a container restart before any results file was written. This rerun used the same code with Python warnings silenced. Results file: `experiments/results/spike347.json`.
- **Data.** Mean test accuracy at u = 1000 over 4 splits:

| dataset | dense | dense2 | gate1 | gate2 | grouplasso | l1logit | forest |
|---|---|---|---|---|---|---|---|
| cancer | 0.903 | 0.905 | 0.929 | 0.946 | 0.945 | 0.946 | 0.939 |
| digits | 0.901 | 0.910 | 0.949 | 0.965 | 0.955 | 0.957 | 0.938 |
| wine | 0.758 | 0.780 | 0.854 | 0.964 | 0.867 | 0.958 | 0.735 |
| synth | 0.669 | 0.664 | 0.742 | 0.818 | 0.738 | 0.826 | 0.729 |
| **average** | **0.808** | **0.815** | **0.868** | **0.923** | **0.876** | **0.922** | **0.835** |

- **u = 0 averages:**

  | dense | dense2 | gate1 | gate2 | grouplasso | l1logit | forest |
  |---|---|---|---|---|---|---|
  | 0.938 | 0.937 | 0.932 | 0.927 | 0.935 | 0.937 | 0.932 |

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H347.1 | **HELD** | gate2 > dense on all 4 datasets (+0.04 to +0.21) | all 4 |
| H347.2 | **HELD** (narrowly) | gate2 0.9232 against L1-logistic 0.9218 and forest 0.8353 | ≥ both |
| H347.3 | **HELD** | \|dense2 − dense\| = 0.0069 | ≤ 0.02 |
| H347.4 | **HELD** | gate2 − grouplasso = +0.0469 | > 0 |
| H347.5 | **HELD** | \|gate1 − grouplasso\| = 0.0080 | ≤ 0.02 |

## What this means

- **The razor law's distinctive prediction holds at scale.**
  - One gate is group lasso: the two are within 0.008.
  - Two gates, a depth-3 diagonal factorisation with a heavier effective tail, beat group lasso by 0.047 averaged over the datasets, and on every dataset (by 0.0005 to 0.098).
  - Dense depth does nothing (0.007).
  - This is the prior-volume reading of Propositions 19 and 21 carried to trained nets with 1000 noise features.
- **Against standard baselines, gate2 ties L1-logistic.**
  - The margin, 0.0014, is far below the split-to-split noise with 4 splits. It loses on synth (0.818 against 0.826) and cancer (0.9456 against 0.9462).
  - It clearly beats random forest (0.835) and the dense MLP (0.808).
  - H347.2 is HELD by its pre-registered letter. The honest reading is "matches L1-logistic, not better".
- **Cost at u = 0.** gate2 is 0.011 below dense when there is no noise (0.927 against 0.938). Its heavier-tailed bias costs a little on dense-signal tasks, as Spike 345 already showed on digits.
- **Caveats.** Only 4 splits and 1 initialisation, reduced after the timing check. Small tabular datasets only.

