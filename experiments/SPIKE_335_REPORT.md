# Spike 335: is the tanh parity-gap learning effect real inert weight, or an artefact of the ratio statistic?

**Date:** 2026-12-28 · **Status:** pre-registered (no counted run yet) · **Follows:** Spike 332 (the ReLU "7×" was a ratio artefact); P500, P504, P509.

## Question

Spike 332 showed that in ReLU networks the per-unit ratio ‖inert‖/‖relevant‖ is dominated by units with tiny relevant norms: parity-gap tasks actually have *smaller* inert weights. The tanh results (Spikes 319, 322, 328, 330) use the same ratio statistic. This spike re-trains exactly Spike 322's u = 2 tanh networks (same seed 32202, deterministic) and records inert and relevant norms separately. A sanity check: the stratified ratio statistic should reproduce Spike 322's 1.32.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H335.1 | The tanh effect is in the inert weights | median per-task inert norm (median over live units), A / N ≥ 1.10 | ≤ 1.00 |
| H335.2 | It survives stratification by live width with norms instead of ratios | stratified inert-norm ratio (Spike 322's weighting) ≥ 1.10 | ≤ 1.00 |

Otherwise NEITHER. If either is broken, P504's "keeps more inert weight" is restated as a ratio effect, and P509's cancellation claim is re-read accordingly.

## Results

(none yet)
