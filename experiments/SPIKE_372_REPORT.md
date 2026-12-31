# Spike 372: blind test of the margin-conditioned prior on fresh and noisy tasks

**Date:** 2026-12-31 · **Status:** answered (HELD ×2, NEITHER ×2, BROKEN ×1) · **Follows:** Spikes 371 (P559) and 369 (P557). **Gaps:** U1, A8.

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

> **Correction (2026-12-31, after the verdicts).** The prior-art note above is wrong in one point. Chiang et al. (ICLR 2023) already compared random and trained nets conditional on normalised loss, and Peleg & Hein (§4.1, read in full since) dispute their conclusion. The idea is theirs. See `charter/LITERATURE_REVIEW.md` §5.

## Results

Run from the pre-registration commit (2ec2682). `experiments/results/spike372.json`. **Gate met:** 200/200 tasks at every k, replicate TV 0.151–0.167, all completions equal Spike 369's.

| flips k (of 12) | plain prior | **margin prior** | path norm (frozen β) | 20 other seeds | margin agreement | path-norm agreement |
|---|---|---|---|---|---|---|
| 0 | −1.656 | −1.227 | −1.063 | −1.047 | 0.858 | 0.874 |
| 1 | −1.493 | −1.103 | −0.990 | −1.004 | 0.874 | 0.892 |
| 2 | −1.563 | −1.154 | −1.038 | −1.060 | 0.863 | 0.884 |
| 4 | −1.729 | −1.263 | −1.114 | −1.103 | 0.842 | 0.868 |
| 6 | −1.511 | −1.056 | −0.962 | −0.984 | 0.873 | 0.891 |

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H372.1 | **HELD** | smallest gain +0.390 | ≥ 0.30 at every k |
| H372.2 | **BROKEN** | worst difference −0.164 (CI −0.239 to −0.090), at k = 0 | held ≥ −0.05; broken < −0.15 |
| H372.3 | **NEITHER** | smallest agreement 0.842, at k = 4 | held ≥ 0.85; broken < 0.80 |
| H372.4 | **HELD** | smallest agreement 0.868 | ≥ 0.85 |
| H372.5 | **NEITHER** | β ratio 0.873–0.969 | held in [0.9, 1.1]; broken outside [0.8, 1.2] |

**A8 closes through H372.4**, by its registered condition. The bar is weak at n = 4: the plain prior already reaches 0.79–0.84, and flipping labels here amounts to changing the task (P557).

## Post hoc (not verdicts; `research/checks/spike372_374_posthoc.py`)

Before fitting β to the margin prior, the registered code adds one count to every completion (total 1000). That puts false mass on completions with high path norm and lowers the implied β. From raw counts the ratio is 1.06, 0.99, 1.00, 1.01, 0.96 for k = 0, 1, 2, 4, 6; every 95 % interval contains 1. This needs a registered test.

## What this means

- On fresh tasks the frozen path-norm law is as good a predictor as 20 other trained seeds. The margin prior is clearly worse than it as a predictor (0.09–0.16 nats).
- Margin conditioning still recovers 65–79 % of the distance from the plain prior to the seeds.
