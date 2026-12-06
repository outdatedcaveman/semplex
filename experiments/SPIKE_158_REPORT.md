# Spike 158: Sparse XOR where nets learn and the kernel does not: flow vs kernel, second attempt

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 156 (P283: with 60 samples in d = 10 the nets did not learn the sparse XOR, so the flow-vs-kernel test had no verdict). **Gaps:** A3, E3.

## Why this test

Spike 156's guard fired because the nets failed. Feature learning is expected to beat kernels on sparse XOR when the sample size lies between the two regimes:
- enough samples for a net to find the two relevant directions (roughly linear in d);
- too few for a rotation-invariant kernel to learn a degree-2 interaction (roughly d²).

With d = 16 and 400 training points both conditions should hold. Everything else is Spike 156 unchanged.

## Design

- **Tasks.** 20; pair (i, j) uniform from 16 coordinates (seed 15,800 + t).
  - x ~ N(0, (6/16) I₁₆), so ‖x‖² ≈ 6.
  - 400 training and 400 test points; y = 1[xᵢxⱼ > 0].
- **Nets, flow and kernel.** Spike 154's functions, unchanged: width 32, 10 net seeds (seed 15,850 + t) and 5 flow seeds (seed 15,860 + t).
- **Measures and hypotheses:** identical to Spike 156.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H158.1 | The flow predicts nets at the seed ceiling | mean `agree_flow / ceiling` ≥ 0.98 | ≤ 0.93 |
| H158.2 | The flow clearly beats the kernel | mean `agree_flow − agree_kernel` ≥ +0.05 | ≤ 0 |
| H158.3 | …on most tasks | flow > kernel on ≥ 80% of tasks | ≤ 50% |

**Guard (unchanged):** if the nets' test accuracy does not exceed the kernel's by ≥ 0.05, H158.2–3 get NO VERDICT.

## Commands

```
python -m experiments.spike158 run
python -m experiments.spike158 analyse
```

## Results

(to be filled after the run)
