# Spike 144: Is the selected completion a fixed point of its own feature kernel?

**Date:** 2026-12-05 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 139 (P262: flow completions are near-fixed points, 97% unchanged over 10× longer runs) and Spike 123 (P247: the empirical NTK at step 100 already completes toward the circuit). **Gaps:** A3, E2 (the form of a derivation).

## Why this test

A derivation needs a fixed-point condition at the function level. The candidate here is **self-consistency**. Let g be the flow's completion and K[g] the tangent kernel of the features the flow built for g. Then g should be what kernel regression with K[g] predicts from the seen cells. If this holds, the flow computes a fixed point of the map g ↦ sign(K[g]-regression), and a theorem can be stated about that map.

The spike also measures when the completion locks into the feature kernel (step 30 or 100), and checks that the initial kernel does *not* already give it. If the initial kernel did, the flow would add nothing.

## Design

- **Tasks and flow.** Spike 139's 200 tasks and its reduced flow (n = 4, width 8, 5 seeds, η = 0.05, readout refit every 10 steps). The seed is the same (13,920), so the runs are identical. Features and the exact readout are recorded at t ∈ {0, 30, 100, 300}.
- **Feature kernel at time t.** K_t(x, x′) = h_t(x)·h_t(x′) + 1 + Σ_j a_j(t)² σ′_j(x) σ′_j(x′) (x·x′ + 1), with a(t) the exact readout fitted to the features at t. Its prediction is the sign of ridge regression on ±1 seen labels, ridge 1e-6 × mean diagonal.
- **Measures**, over fitted runs (fit at t = 300):
  - `self_t`: the share of runs where the K_t prediction equals the final (t = 300) completion on all 4 held-out inputs, for each t.
  - Exploratory: `self_300` restricted to runs whose completion is non-minimal (Spike 139's misses).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H144.1 | The completion is self-consistent with its own feature kernel | `self_300` ≥ 0.95 | < 0.80 |
| H144.2 | The completion locks in early | `self_100` ≥ 0.85 | ≤ 0.60 |
| H144.3 | The initial kernel does not already give it | `self_0` ≤ 0.70 | ≥ 0.90 |

Anything else is *neither*.

**Pre-stated reading.**
- **All held:** the flow computes a self-consistent completion, a fixed point of g ↦ sign(K[g] regression) reached from the initial kernel's prediction. The derivation target becomes: the stable fixed points of that map are minimum-cost completions, except where the initial kernel's prediction is itself stable (Spike 143).
- **H144.1 broken:** the final completion is not what its own tangent kernel predicts. The readout's nonlinearity (logistic fit) then matters, and a kernel-level fixed-point theorem would be the wrong form.

## Commands

```
python -m experiments.spike144 run
python -m experiments.spike144 analyse
```

## Results

(to be filled after the run)
