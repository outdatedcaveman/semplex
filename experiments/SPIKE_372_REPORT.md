# Spike 372: blind test of the margin-conditioned prior on fresh and noisy tasks

**Date:** 2026-12-31 · **Status:** pre-registered · **Follows:** Spikes 371 (P559) and 369 (P557). **Gaps:** U1, A8.

**Prior art (AGENTS rule 9).** Shared mind and library unreachable. Read in the published PDFs: Farhang et al. (ICML 2022) §4.2, §5.1, §6.1; Peleg \& Hein (arXiv:2407.03848) abstract, §1–3. Farhang et al. match Frobenius margins between a randomly sampled net and a net trained to mimic its outputs, and still find different test accuracy at some widths. Peleg \& Hein find SGD margins grow with width while random nets do not. Neither conditions random nets on a trained net's margin. The ingredients are theirs and Mingard et al.'s; no novelty is claimed for the idea.

## Design

- **Tasks and nets.** Spike 369's 200 fresh tasks at k = 0, 1, 2, 4, 6 flipped labels (none was used to develop either law), retrained with its seeds so that margins are available. Check: completions must equal Spike 369's stored nets.
- **Margin prior (0 constants).** Initialisation prior conditioned on fitting the (noisy) seen labels with margin / path norm ≥ m, m = median of seeds 0–19 per task. Subset simulation, two replicates of 2000 particles.
- **Path-norm law (constant frozen).** exp(−3.2557·PN), β as frozen in Spike 218. PN for every function is the mean of Spike 217's LP values over its symmetry class.
- **Scoring.** Seeds 20–39. Agreement as in Spike 369, whose ceilings were 0.893–0.913.
- **Gate per k.** λ = 1 reached on ≥ 180 tasks and replicate TV ≤ 0.20.

## Hypotheses (over all five k unless stated)

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H372.1 | The margin prior beats the plain prior on unseen tasks | gain ≥ 0.30 nats/run at every k | ≤ 0.10 at any k |
| H372.2 | It matches the frozen path-norm law | margin − path norm ≥ −0.05 at every k | < −0.15 at any k |
| H372.3 | A8's registered bar, margin prior | agreement ≥ 0.85 at k = 1, 2, 4, 6 | < 0.80 at any |
| H372.4 | A8's registered bar, frozen path-norm law | agreement ≥ 0.85 at k = 1, 2, 4, 6 | < 0.80 at any |
| H372.5 | It predicts the path-norm constant | implied β / measured β ∈ [0.9, 1.1] at every k | outside [0.8, 1.2] at any k |

Outcomes between the bounds are NEITHER. **A8 closes if H372.3 or H372.4 holds** (its registered condition is that *a* predictor reaches 0.85).

## Results

(to be filled after the run)
