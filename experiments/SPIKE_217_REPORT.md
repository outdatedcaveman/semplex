# Spike 217: Is the selection law's cost the exact path norm rather than circuit size?

**Date:** 2026-12-10 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 210 (P340): P ∝ exp(−β·circuit cost − κ·kernel distance);
- Spike 155 (P282): the minimum-path-norm LP argmin matches nets 76%;
- P296 (Lean): on the rescaling orbit, the minimal ℓ₂ weight cost equals the ℓ₁ path norm.

**Theory:** `research/DERIVATION_SELECTION_LAW.md` Step 2: the rich end of the law maximises the F₁ margin, so the dynamics' own cost is the path norm, and circuit size is its discrete proxy. **Gaps:** U1, E2.

## Design

- **Data.** Spike 139's 200 tasks at n = 4 and their nets (10 tanh seeds, Adam), as in Spike 210. Same 16 completions per task, same kernel term K, same even/odd held-out fitting.
- **Path norm PN(g).** For each completion g (labels on all 16 inputs), PN(g) is the minimum ℓ₁ path norm of a tanh dictionary network that fits g with margin 1. This is Spike 155's LP and dictionary (scales {1, 2, 4, 8}), with 2,000 directions per scale instead of 4,000 for run time (seed 15_500 as there). A completion the LP cannot fit gets PN = the task's maximum PN + 1.
- **Models**, each a distribution over the 16 completions:
  - **M2:** exp(−β·C);
  - **MP:** exp(−β·PN);
  - **M4:** exp(−β·C − κ·K);
  - **MPK:** exp(−β·PN − κ·K);
  - **M3:** exp(−β₁·C − β₂·PN − κ·K).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H217.1 | Path norm alone is at least as good a cost as circuit size | ll(MP) − ll(M2) ≥ +0.02 nats/run | ≤ −0.05 |
| H217.2 | Path norm carries information beyond circuit size | ll(M3) − ll(M4) ≥ +0.02 | ≤ 0 |
| H217.3 | The dynamics' own cost wins in the two-term law | ll(MPK) − ll(M4) ≥ +0.01 | ≤ −0.03 |

Anything between the two bounds is NEITHER.

## Commands

```
python -m experiments.spike217 run
python -m experiments.spike217 analyse
```

## Bug fixed before any verdict

The first `analyse` crashed: `spike210.heldout` sizes the feature vector by calling the feature function on a dummy completion `{"C": 0, "K": 0}`, which has no path-norm field "P". The feature functions now read `c.get("P", 0.0)`. This changes only the dummy probe, not any real feature value. No verdict had been computed.
