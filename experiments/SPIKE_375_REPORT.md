# Spike 375: does the trained margin imply the path-norm constant, at widths never tested?

**Date:** 2026-12-31 · **Status:** pre-registered · **Follows:** Spikes 372–374 (P561–P564). **Gap:** U1.

P564 is post hoc: once an add-one smoothing step was removed, the initialisation prior conditioned on the trained margin implied β within 6 % of the measured value on fresh n = 4 tasks. The estimator was chosen after seeing that. Here it is fixed first and tested at widths 4, 16 and 32; every margin-prior result so far used width 8.

**Prior art (AGENTS rule 9).** Shared mind and library unreachable. Peleg \& Hein (arXiv:2407.03848; abstract and §1–3 read) report that SGD's normalised margin grows with width while random nets' does not. Their normalisation and setting differ from ours (normalised by path norm here). No novelty is claimed for conditioning on a margin.

## Design

- **Tasks.** 200 fresh functions (100 of cost 3, 100 of cost 4), in neither Spike 139 nor Spike 369; 12 of 16 cells seen.
- **Nets.** Spike 139's recipe (Adam, wd 0.03, 3000 steps, init std 0.5) at widths 4, 16, 32; 40 seeds. m = per-task median normalised margin of fitted seeds 0–19 (at least 5 needed); scoring on seeds 20–39.
- **Prior.** Subset simulation at the same width, to margins 0, m/2 and m; two replicates of 2000 particles.
- **Estimator, fixed now.** Implied β: exp(−β·PN) fitted to the mean of the two replicates' **raw** sampler frequencies, no smoothing. Measured β: the same fit to the scored nets. PN is width-free (Spike 217's dictionary LP, class-averaged).
- **Gate.** At every width: m reached on ≥ 180 tasks and replicate TV ≤ 0.20. H375.4 does not use the sampler and is not gated.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H375.1 | The trained margin implies the measured constant | implied/measured β in [0.90, 1.10] at all three widths | outside [0.80, 1.25] at any |
| H375.2 | It is the trained margin that matters, not fitting alone | ratio at m/2 ≤ 0.85 at all three | ≥ 0.95 at any |
| H375.3 | Conditioning predicts better than the plain prior | gain ≥ 0.20 nats/run at all three | ≤ 0 at any |
| H375.4 | Trained margins grow with width | median over tasks of m(32)/m(4) ≥ 1.10 | ≤ 1.00 |

Outcomes between the bounds are NEITHER. Log-likelihoods still use add-one smoothing on 1000, because a run on a completion with zero counts would otherwise score −∞. The smoothed implied β is reported beside the raw one.

## Results

(to be filled after the run)
