# Spike 378: does the normalised margin set the path-norm law's sharpness in regimes the relation was not fitted on?

**Date:** 2027-01-02 · **Status:** pre-registered · **Follows:** Spikes 376 (raw-margin law broken), 238 and 234 (P368, P364), 222 (P352). **Gap:** U1.

Spike 376 refuted the raw-margin law. Post hoc, over its 26 distinct cells, β follows the *normalised* seen margin μ (minimum margin over path norm; median over fitted nets): rank correlation 0.90, and

**β = exp(3.1956)·μ^0.6487**, largest log residual 0.12.

The same curve also matches Spike 373's 12 cells within about 6 %, but those repeat settings it was fitted on. Here it is frozen and sent to regimes where β is known to move for other reasons: label smoothing and squared loss (where the *raw* margin explained β under GD), initial weight scale, and weight decay. The raw-margin law is the rival, frozen as in Spike 376.

**Searches (AGENTS rule 9).** Knowledge graph, `knowledge_research` on what sets the sharpness of the implicit bias: coverage reported low (0.34); the one relevant paper is Portilheiro et al. (arXiv:2611.27889), already tested here as an account of the Occam pull and refuted (P226). Library references on margin, width and path norm: Ji & Telgarsky 2020, Neyshabur et al. 2017, Razin & Cohen 2020 (titles only). No novelty is claimed.

## Design

- **Tasks.** 200 fresh n = 4 functions (none in Spikes 139, 369, 375, 376), 12 of 16 cells seen. 20 seeds, width 16, 3000 steps.
- **GD arms** (lr 1, init std 0.5, logistic loss unless stated): label smoothing ε = 0.2, 0.05, 0.01; squared loss on ±1 targets (lr 0.1); first-layer init std 0.25 and 1.0; output init std 2.0.
- **Adam arms** (decoupled decay): wd 0.1; wd 0.3; lr 0.003 with wd 0.03.
- Arms with fit rate < 0.5 are excluded and listed. **Gate:** at least 7 of 10 arms remain; otherwise all verdicts are NEITHER.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H378.1 | The frozen normalised-margin law predicts β everywhere | max relative error ≤ 0.10 | any > 0.25 |
| H378.2 | It beats a constant β | mean error ≤ half that of 3.2557 | ≥ that of the constant |
| H378.3 | It beats the raw-margin law | mean error ≤ half of it | ≥ it |
| H378.4 | β is ordered by μ | Spearman ≥ 0.8 across arms | ≤ 0.4 |

Outcomes between the bounds are NEITHER.

## Results

(to be filled after the run)
