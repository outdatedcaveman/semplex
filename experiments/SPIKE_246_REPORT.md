# Spike 246: Mechanism reuse: dose-response in conflict size

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 243 (P371). With 2 conflicting seen cells, completions follow the donor's held labels 88% of the time against 51% for fresh nets, and removing the first layer abolishes the effect.

**Prediction (law + reuse):** the more the donor A conflicts with B's seen data, the more of A's mechanism must be rewritten, and the less of it survives to steer the held cells. Agreement should fall as the conflict grows, but stay above fresh while much of A survives.

## Design

- **As Spike 243** (100 tasks × 10 seeds, width 32, GD lr 0.3, 4,000 + 4,000 steps; init seed 24_301), except that the donor flips k seen cells, with k ∈ {1, 2, 4, 6}.
- **Fixed donor pattern.** g_A is drawn from its own stream (numpy seed 24_600), the flipped cells from another (24_601 + k). So every k shares the same held-out pattern g_A.
- **Fresh baseline:** Spike 243's FRESH nets. They do not depend on A, and are scored against this g_A.
- **Law per k:** exp(−β₁·PN − β₂·Ham(g, g_A)) against PN alone (ridge λ = 1, even/odd split).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H246.1 | Dose-response | agree(REUSE_k) strictly decreasing in k | It increases by more than 0.02 between any adjacent k |
| H246.2 | Persistence at heavy conflict | agree(REUSE_6) − agree(FRESH) ≥ 0.10 | ≤ 0.02 |
| H246.3 | The reuse term is needed at every k | ll(PN + Ham) − ll(PN) ≥ 0.10 at all four k | < 0.03 at any k |

Anything between the bounds is NEITHER.

**Guard:** if any arm fits fewer than 50% of runs, every verdict is NO VERDICT.
