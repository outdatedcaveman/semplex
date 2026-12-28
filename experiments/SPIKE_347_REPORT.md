# Spike 347: gated MLPs at scale against feature-selection baselines

**Date:** 2026-12-28 · **Status:** pre-registered · **Follows:** Spike 345 (P527); Propositions 19 and 21 in `research/RAZOR_LAW.md`.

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
