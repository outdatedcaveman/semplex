# Spike 145: The lazy side with plain gradient descent: does the tangent kernel take over there?

**Date:** 2026-12-05 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 138 (P263: in a lazy Adam arm the flow drops to 93% of the ceiling, but each net's own initial tangent kernel predicts it worse still; H138.3 broken). **Gap:** A3 (the lazy side of the boundary).

## Why this test

Spike 138 left two explanations for H138.3:
- (a) Adam is not kernel gradient flow: its per-parameter normalisation changes the effective kernel.
- (b) At α = 30 features still moved about 10%.

This spike removes both. It uses plain full-batch gradient descent and a larger scale, α = 100. Lazy-training theory then predicts something exact: the net follows its **linearised** dynamics, i.e. kernel gradient descent with the initial tangent kernel on the same logistic loss, with the same step and the same number of steps. That linearised run is simulated directly, so the comparison is exact, not a ridge approximation.

## Design

- **Tasks.** All 300 Spike 36 n = 6 tasks with a minimum circuit.
- **Nets.**
  - Width 32, tanh, N(0, 0.5²) initialisation, centred scaled output f = α(g(θ) − g(θ₀)).
  - Plain full-batch gradient descent on the mean logistic loss over seen inputs, step 0.3/α², 4,000 steps. The step is set below the logistic-GD stability limit of the width-32 tangent kernel: its top eigenvalue over 48 seen inputs, divided by 48, is about 7.7, so the limit is about 1.0, no weight decay.
  - α ∈ {1, 100}, 10 seeds, seed 14,500 (the same initial weights in both arms).
- **Linearised prediction (per net).** f_lin(t+1) = f_lin(t) − 0.3·K₀ (p − y)⊙C/|C| over 4,000 steps from f_lin = 0, with K₀ the net's initial tangent kernel on the 64 inputs. Its sign on held-out inputs is the prediction. Since the step is 0.3/α², the linearised dynamics is identical in both arms.
- **Reduced model.** Spike 137's width-32 outputs, reused.
- **Measures, per α.**
  - `move` (relative first-layer movement, median);
  - `agree_model`, `agree_lin` (each net against its own linearised run), `ceiling` (Spike 133's procedure);
  - fit rate.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H145.1 | Manipulation check: α = 100 with GD is lazy | `move`(100) ≤ 0.05 × `move`(1) | ≥ 0.2 × |
| H145.2 | With GD in the lazy limit, the tangent kernel takes over | `agree_lin` ≥ 0.98 at α = 100 | ≤ 0.93 |
| H145.3 | Past the boundary the kernel beats the flow | `agree_lin − agree_model` ≥ +0.02 at α = 100 | ≤ 0 |

Anything else is *neither*. **Guard:** if H145.1 is not held, H145.2–3 get NO VERDICT. Fit rate is reported for each arm, and measures use fitted nets only.

**Pre-stated reading.**
- **H145.2–3 held:** the boundary is a genuine regime change. On the lazy side, with GD, the net *is* its linearisation, and the kernel is the account. Spike 138's failure was then an Adam effect.
- **H145.2 broken:** even plain-GD lazy nets at α = 100 do not follow their linearisation over 4,000 steps on these tasks. That would point at the logistic loss driving parameters far over long times, a known limit of lazy theory for classification.

## Commands

```
python -m experiments.spike145 run
python -m experiments.spike145 analyse
```

## Results

`experiments/results/spike145.json`; raw outputs in `spike145_raw/`. 300 tasks × 10 seeds per arm; every net fit in both arms. The workers were restarted after both arms had finished and been written; no rerun was needed.

| α | first-layer movement | reduced flow | own linearised run | seed ceiling |
|---|---|---|---|---|
| 1 (GD) | 0.671 | **0.931** (0.974 of ceiling) | 0.906 | 0.955 |
| 100 (GD) | 0.010 | 0.860 | **0.997** | 0.917 |

### Verdicts

- **H145.1 HELD** (manipulation check). Movement at α = 100 is 0.015 of that at α = 1 (bar ≤ 0.05).
- **H145.2 HELD.** Each lazy net agrees with its own linearised kernel run on 99.7% of held-out inputs (bar ≥ 0.98).
- **H145.3 HELD.** At α = 100 the linearised kernel beats the reduced flow by +0.138 (bar +0.02).

### What this means

- **The boundary is a genuine regime change.** With plain gradient descent in the lazy limit, a trained net *is* its linearisation (99.7%). There, the tangent kernel is the account and the feature-learning flow is not (0.860). In the feature-learning arm it is the other way round (flow 0.931, linearisation 0.906).
- **Spike 138's broken H138.3 was an Adam effect.** Adam's per-parameter normalisation changes the effective kernel, so lazy *Adam* nets do not follow the plain tangent kernel. With GD they do, exactly.
- **Exploratory.** At α = 1 with plain GD the flow reaches 97.4% of the ceiling, a little below the ≥ 98% it reached for AdamW nets (P256, P261). GD nets with this step learn features somewhat less (movement 0.67 vs 1.46 under Adam in Spike 138).
- **Limits.** Width 32, one step size, 4,000 steps.
