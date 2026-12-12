# Spike 263: Does the speed of fitting set transformer β?

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 262 (P390). The transformer law is set during the fitting transient (about 50 steps at lr 3·10⁻³) and then frozen. If the law is whatever the fitting dynamics deliver, the speed of fitting should matter.

## Design

- **Training:** Spike 228's transformer and recipe (100 tasks × 5 seeds), with Adam lr ∈ {3·10⁻⁴, 3·10⁻²} (torch seeds 26_300 and 26_301) for 1,500 steps. Spike 228's lr 3·10⁻³ is the middle arm.
- **Measured per arm:** fit rate and β of the TV law. Also, at the end, the median ratio of mean |z| on held cells to mean |z| on seen cells: does the margin grow on held-out inputs?

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H263.1 | The fitting speed sets transformer β | \|β(3·10⁻⁴) − β(3·10⁻²)\| / β(3·10⁻³) ≥ 0.20 | < 0.05 (β fixed by the architecture) |

Anything between the bounds is NEITHER.

**Guard:** an arm fitting fewer than 50% of runs is excluded. If both arms are excluded, the verdict is NO VERDICT.
