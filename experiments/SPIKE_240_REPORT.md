# Spike 240: A dense β(margin) calibration, tested prospectively on Adam

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 238 (P368): label smoothing caps β.
- Spike 239 (P369): a 3-point relation predicts logistic GD β within 3–6%, with systematic underprediction.

**Theory:** `research/MARGIN_FLOW_THEORY.md`. If the attained margin is the state variable that sets β, a calibration over many margin caps should predict β for any optimiser, given that optimiser's attained margin.

## Design

- **Calibration arms:** GD lr 0.3, Spike 224's tasks and init (seed 22_400), centred output, label smoothing ε ∈ {0.3, 0.1, 0.03, 0.01, 0.003, 0.001, 0.0003}, t = 16,000.
- **Recorded per arm:** β (one-parameter path-norm law) and the median over fitted nets of the mean seen-cell margin m.
- **Calibration curve:** β = a + b·ln m, least squares over the 7 arms using **measured** m, not the theoretical cap.
- **Prospective test (primary):** Adam as in Spike 224 (lr 0.03, seed 22_401, unsmoothed). At t = 1,000 and 4,000, record m and β, and predict β from m with the frozen curve.
- **Retrodiction (secondary, already observed):** Spike 239's three GD logistic points.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H240.1 | β is a single function of margin across smoothing levels | Calibration R² ≥ 0.95 and every residual ≤ 5% | R² < 0.80 |
| H240.2 | The curve predicts Adam β from Adam's margin (prospective) | Both Adam errors ≤ 5% | Either error > 15% |
| H240.3 | The curve retrodicts GD logistic β | All three Spike 239 errors ≤ 5% | Any error > 15% |

Anything between the bounds is NEITHER.

**Guard:** if fewer than 50% of nets in an arm fit, that arm is excluded. If fewer than 5 arms remain, H240.1 is NO VERDICT.
