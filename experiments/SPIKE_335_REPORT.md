# Spike 335: is the tanh parity-gap learning effect real inert weight, or an artefact of the ratio statistic?

**Date:** 2026-12-28 · **Status:** answered (HELD ×2) · **Follows:** Spike 332 (the ReLU "7×" was a ratio artefact); P500, P504, P509.

## Question

Spike 332 showed that in ReLU networks the per-unit ratio ‖inert‖/‖relevant‖ is dominated by units with tiny relevant norms: parity-gap tasks actually have *smaller* inert weights. The tanh results (Spikes 319, 322, 328, 330) use the same ratio statistic. This spike re-trains exactly Spike 322's u = 2 tanh networks (same seed 32202, deterministic) and records inert and relevant norms separately. A sanity check: the stratified ratio statistic should reproduce Spike 322's 1.32.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H335.1 | The tanh effect is in the inert weights | median per-task inert norm (median over live units), A / N ≥ 1.10 | ≤ 1.00 |
| H335.2 | It survives stratification by live width with norms instead of ratios | stratified inert-norm ratio (Spike 322's weighting) ≥ 1.10 | ≤ 1.00 |

Otherwise NEITHER. If either is broken, P504's "keeps more inert weight" is restated as a ratio effect, and P509's cancellation claim is re-read accordingly.

## Results

Run 2026-12-28 (`experiments/results/spike335.json`, raw `spike335_runs.json`).

| ID | Verdict | Measured |
|---|---|---|
| H335.1 | **HELD** | median per-task inert norm A / N = 2.31 |
| H335.2 | **HELD** | stratified inert-norm ratio 1.81 (relevant-norm ratio 1.33) |

Sanity check: the re-trained networks reproduce Spike 322's stratified ratio statistic exactly (1.318), so the replication is deterministic.

**Reading.** In tanh networks the parity-gap effect is real inert weight, not a ratio artefact. Parity-gap tasks end with about 2.3× larger inert norms per task, and 1.8× within live-width strata. P504 and P509 stand. The ratio statistic actually *understated* the effect, because relevant norms are also larger (1.33×). The ReLU claim (P512) is the one that was an artefact (P514). In ReLU networks there is no retention effect at all.
