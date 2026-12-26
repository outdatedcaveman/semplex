# Spike 256: Does removing layer norm move the transformer's energy towards the path norm?

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** `research/TRANSFORMER_BASIS.md`, prediction 2. Scale invariance from layer norm is conjectured to be what makes the transformer's energy sensitivity rather than norm.

## Design

- **NOLN arm:** Spike 228's transformer and recipe with every layer norm replaced by the identity. Torch seed 25_600, 100 tasks × 5 seeds, Adam. The learning rate is 1·10⁻³, lower for stability without layer norm; 3,000 steps.
- **LN arm:** Spike 228's completions.
- **Measure:** Δ = ll(L_PN) − ll(L_TV) per arm (held out).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H256.1 | Without layer norm, the energy moves towards the path norm | Δ_NOLN − Δ_LN ≥ 0.30 | ≤ 0 |
| H256.2 | The path-norm law improves in absolute terms | ll_NOLN(L_PN) − ll_LN(L_PN) ≥ 0.20 | ≤ 0 |

Anything between the bounds is NEITHER.

**Guard:** if fewer than 50% of NOLN runs fit, both verdicts are NO VERDICT.
