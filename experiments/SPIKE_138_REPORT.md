# Spike 138: Where does the mechanism stop? The lazy-regime boundary

**Date:** 2026-12-05 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 137 (P261: the reduced flow predicts width-32 and width-128 nets at the seed ceiling). **Gap:** A3.

## Why this test

The reduced model is a feature-learning account: units move by their local residual correlation. In the lazy (kernel) regime features barely move, and trained nets should follow their initial tangent kernel instead. If the flow were a generic predictor of "what a net fitting these cells does", it would predict lazy nets as well. If it is a mechanism of feature learning, its accuracy should fall where the regime turns lazy, and the empirical tangent kernel should take over. Every net tested so far used standard parameterisation; no test has yet shown the account can fail.

## Design

- **Tasks.** All Spike 36 n = 6 tasks with a minimum circuit (300), 48 of 64 inputs seen.
- **Nets (new).**
  - Width 32, tanh, the Spike 36 initialisation (N(0, 0.5²) weights).
  - Centred, scaled output: f(x) = α·(g(x; θ) − g(x; θ₀)), with g the usual two-layer net.
  - Adam (β 0.9, 0.999), learning rate 0.03/α, no weight decay (decay would pull θ away from θ₀ and break laziness), 3,000 full-batch steps on the mean logistic loss over seen inputs.
  - α ∈ {1, 30}: α = 1 is the feature-learning control, α = 30 the lazy arm. 10 seeds per task, seed 13,800 (the same initial weights in both arms).
- **Reduced model.** Spike 137's width-32 model outputs (`spike137_raw/model_m32.json`), reused unchanged. The model has no α: it is the feature-learning account.
- **Empirical tangent kernel (eNTK).** For each net, K₀(x, x′) = ∇θ g(x; θ₀)·∇θ g(x′; θ₀). Its prediction is the sign of kernel ridge regression on ±1 labels over the seen inputs, with ridge 1e-6 × mean diagonal.
- **Measures, per α.**
  - `move`: median relative first-layer movement ‖W₁ − W₁⁰‖ / ‖W₁⁰‖ (with biases).
  - `agree_model`: agreement of fitted nets with the reduced model's majority on held-out inputs.
  - `ceiling`: Spike 133's leave-one-out majority-of-5 ceiling.
  - `agree_entk`: agreement of each fitted net with its own eNTK prediction.
  - Fit rate.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H138.1 | Manipulation check: α = 30 is lazy | `move`(30) ≤ 0.2 × `move`(1) | `move`(30) ≥ 0.5 × `move`(1) |
| H138.2 | The account is bounded by feature learning | `agree_model/ceiling` ≥ 0.98 at α = 1 **and** ≤ 0.95 at α = 30 | ≥ 0.98 at α = 30 |
| H138.3 | In the lazy regime the tangent kernel is the account | `agree_entk − agree_model` ≥ +0.02 at α = 30 | ≤ 0 |

Anything else is *neither*. **Guard:** if H138.1 is not held, H138.2 and H138.3 get NO VERDICT. A fit rate below 0.9 in either arm is reported, and the measures use fitted nets only.

**Pre-stated reading.**
- **All held:** the flow is a mechanism of feature learning with a located boundary. Past the boundary the kernel takes over, as the lazy-training theory says. This also confirms the account can fail.
- **H138.2 broken:** the flow predicts lazy nets too, so its success is not evidence for feature learning specifically. The mechanism reading of P255–P261 would have to be weakened to "a good completion rule".

## Commands

```
python -m experiments.spike138 run
python -m experiments.spike138 analyse
```

## Results

`experiments/results/spike138.json`; raw outputs in `spike138_raw/`. 300 tasks, 10 seeds per arm; every net fit (fit rate 1.0 in both arms).

| α | first-layer movement (median) | reduced model | own eNTK | seed ceiling | model / ceiling |
|---|---|---|---|---|---|
| 1 | 1.455 | **0.947** | 0.758 | 0.959 | **0.987** |
| 30 | 0.108 | 0.844 | 0.823 | 0.906 | **0.931** |

### Verdicts

- **H138.1 HELD** (manipulation check). First-layer movement at α = 30 is 0.074 of that at α = 1 (bar ≤ 0.2).
- **H138.2 HELD.** The reduced model reaches 98.7% of the ceiling at α = 1, and only 93.1% at α = 30 (bars ≥ 0.98 and ≤ 0.95).
- **H138.3 BROKEN.** In the lazy arm each net's own initial tangent kernel predicts it *worse* than the reduced model does (0.823 vs 0.844, bar +0.02 for the kernel).

### What this means

- **The account has a located boundary, and it can fail.** When features are held near initialisation, the flow's accuracy falls from the ceiling to 93% of it. So the flow's success elsewhere is evidence about feature learning, not a property of any learner that fits these cells.
- **The lazy regime is not the kernel account here either.** The tangent-kernel ridge predictor improves sharply in the lazy arm (0.758 → 0.823), but it stays below the flow and well below the ceiling. Lazy nets also agree with each other less (ceiling 0.959 → 0.906).
  - Two reasons are likely, and this spike does not separate them. First, Adam is not kernel gradient flow: its per-parameter normalisation changes the effective kernel. Second, a 10% first-layer movement still leaves some feature learning at α = 30.
  - The prediction "past the boundary the tangent kernel takes over" is refuted as stated, for this recipe.
- **Limits.** One lazy scale (α = 30), width 32, Adam. A plain gradient-descent lazy arm and larger α would be needed to reach the strict kernel limit.
