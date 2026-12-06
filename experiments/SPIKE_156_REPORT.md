# Spike 156: Flow vs kernel where they must disagree: sparse XOR hidden in real-valued noise

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 154 (P279: the flow is at the seed ceiling on raw digits, but the kernel is nearly as good there, so that data could not separate the accounts). **Gaps:** A3, E3.

## Why this test

On near-linearly-separable data, feature learning hardly changes which side a test point falls on. A real-valued task where it *must* matter is a sparse XOR: y = [x_i x_j > 0] for two of d = 10 Gaussian coordinates, with the other 8 pure noise. With a few dozen samples, the rotation-invariant kernel spreads its capacity over all directions and should do poorly. Nets that learn features can find the two relevant directions. If the flow is the account of feature learning, it should track the nets here, far from the kernel.

## Design

- **Tasks.** 20: for task t, the pair (i, j) is drawn uniformly from the 10 coordinates (seed 15,600 + t).
  - x ~ N(0, 0.6 I₁₀), so that ‖x‖² ≈ 6, matching the n = 6 ±1 setting.
  - 60 training points and 400 test points, with y = 1[xᵢxⱼ > 0].
- **Nets, flow and kernel.** Spike 154's functions, unchanged:
  - `nets`: tanh width 32, AdamW lr 0.03, wd 0.03, 3,000 steps, 10 seeds, seed 15,650 + t;
  - `flow`: the reduced flow, width 32, 300 steps, 5 seeds, seed 15,660 + t;
  - `kernel_pred`: the infinite-width NTK of this initialisation, by Monte Carlo, with ridge.
- **Measures** (test points, fitted nets): `agree_flow`, `agree_kernel`, `ceiling`, and test accuracies.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H156.1 | The flow predicts nets at the seed ceiling on a feature-learning task | mean `agree_flow / ceiling` ≥ 0.98 | ≤ 0.93 |
| H156.2 | Here the flow clearly beats the kernel | mean `agree_flow − agree_kernel` ≥ +0.05 | ≤ 0 |
| H156.3 | …on most tasks | flow > kernel on ≥ 80% of tasks | ≤ 50% |

Anything else is *neither*. **Guard:** if the nets' mean test accuracy does not exceed the kernel's by ≥ 0.05 (feature learning not needed), H156.2–3 get NO VERDICT.

**Pre-stated reading.**
- **All held:** on real-valued data where feature learning matters, the flow, and not the kernel, is the account. Together with P279 this establishes the mechanism off the Boolean atlas.
- **H156.1 broken:** the flow's account fails exactly when features must be found in continuous noise. That would limit it to settings where the relevant features are already present at initialisation.

## Commands

```
python -m experiments.spike156 run
python -m experiments.spike156 analyse
```

## Results

(to be filled after the run)
