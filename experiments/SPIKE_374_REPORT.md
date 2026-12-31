# Spike 374: the margin-conditioned prior at n = 6

**Date:** 2026-12-31 · **Status:** pre-registered · **Follows:** Spikes 371 (P559) and 218 (P348). **Gap:** U1.

**Prior art (AGENTS rule 9).** Shared mind and library unreachable. Read in the published PDFs: Farhang et al. (ICML 2022) §4.2, §5.1, §6.1; Peleg \& Hein (arXiv:2407.03848) abstract, §1–3. Farhang et al. match Frobenius margins between a randomly sampled net and a net trained to mimic its outputs, and still find different test accuracy at some widths. Peleg \& Hein find SGD margins grow with width while random nets do not. Neither conditions random nets on a trained net's margin. The ingredients are theirs and Mingard et al.'s; no novelty is claimed for the idea.

## Design

- **Tasks.** Spike 218's 100 n = 6 tasks: 58 of 64 inputs seen, 64 completions each. Its LP path norms are reused.
- **Nets.** Spike 139's recipe at n = 6, 20 fresh seeds (37400). m = per-task median of seeds 0–9; scoring on seeds 10–19.
- **Prediction.** Subset simulation to margin 0 (the plain prior), m/2 and m. Two replicates, 4000 particles. Counts scaled to 1000, add-one over 64.
- **Reference.** exp(−3.2557·PN), frozen, as in Spike 218.
- **Gate.** m reached on ≥ 90 of 100 tasks; replicate TV at m ≤ 0.25. Only reached tasks are scored, for all predictors alike. The sampler may fail here: the event is far rarer than at n = 4.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H374.1 | Conditioning beats the plain prior | gain ≥ 0.30 nats/run | ≤ 0 |
| H374.2 | It is close to the frozen path-norm law | margin − path norm ≥ −0.15 | < −0.50 |
| H374.3 | It predicts the path-norm constant | implied β / measured β ∈ [0.85, 1.15] | outside [0.7, 1.3] |

Outcomes between the bounds are NEITHER.

## Results

(to be filled after the run)
