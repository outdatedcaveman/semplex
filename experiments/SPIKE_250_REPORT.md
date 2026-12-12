# Spike 250: Adam under label smoothing: does Adam lie on GD's β(margin) curve?

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 240 (P370). Unsmoothed Adam's β is 12–13% below GD's β(margin) curve at its (larger) measured margins.

**Two readings:**
- **(a)** Adam's ℓ₂ margin is the wrong state variable: Adam's implicit bias is towards a different margin geometry. Then Adam sits below GD's curve at every margin, with its own offset or slope.
- **(b)** The discrepancy is specific to unsmoothed dynamics (Adam's late-time margin inflation). Then, once smoothing caps the margin, Adam lands on GD's curve.

## Design

- **Arms:** Adam as in Spikes 224 and 240 (lr 0.03, seed 22_401, Spike 224's tasks and init), label smoothing ε ∈ {0.1, 0.01, 0.001}, t = 4,000.
- **Measured per arm:** β and the median mean seen-cell margin m.
- **Curve:** GD's β = 1.146 + 1.072·ln m, frozen from P370.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H250.1 | Reading (a): Adam is systematically below GD's curve | (β_pred − β_obs) / β_obs ≥ 0.06 in all three arms | ≤ 0.03 in all three arms (reading (b)) |
| H250.2 | Adam has its own log-margin law | A fit of β = a + b·ln m over the 3 smoothed arms plus Spike 240's two unsmoothed Adam points has R² ≥ 0.90 | R² < 0.70 |

Anything between the bounds is NEITHER.

**Guard:** if any arm fits fewer than 50% of runs, every verdict is NO VERDICT.
