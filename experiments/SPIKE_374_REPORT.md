# Spike 374: the margin-conditioned prior at n = 6

**Date:** 2026-12-31 · **Status:** answered (NEITHER ×1, HELD ×1, BROKEN ×1) · **Follows:** Spikes 371 (P559) and 218 (P348). **Gap:** U1.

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

> **Correction (2026-12-31, after the verdicts).** The prior-art note above is wrong in one point. Chiang et al. (ICLR 2023) already compared random and trained nets conditional on normalised loss, and Peleg & Hein (§4.1, read in full since) dispute their conclusion. The idea is theirs. See `charter/LITERATURE_REVIEW.md` §5.

## Results

Run from the pre-registration commit (2ec2682). `experiments/results/spike374.json`. **Gate met, narrowly:** 100/100 tasks reached; replicate TV 0.229 at m (≤ 0.25). The conditioned event has median prior probability e^(−52).

| predictor | log-likelihood per run | agreement |
|---|---|---|
| uniform | −4.159 | – |
| plain prior | −1.143 | 0.917 |
| margin prior, m/2 | −0.920 | – |
| **margin prior, m** | **−0.933** | 0.939 |
| path norm, frozen β | −0.932 | 0.930 |

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H374.1 | **NEITHER** | +0.210 (CI 0.082–0.328) | held ≥ 0.30; broken ≤ 0 |
| H374.2 | **HELD** | −0.001 (CI −0.126 to +0.123) | ≥ −0.15 |
| H374.3 | **BROKEN** | β ratio 0.561 (1.83 / 3.26) | held in [0.85, 1.15]; broken outside [0.7, 1.3] |

## Post hoc (not verdicts; `research/checks/spike372_374_posthoc.py`)

- **H374.3's failure is mostly an analysis artefact of ours.** Before fitting β to the margin prior, the registered code adds one count to every completion (total 1000). That puts false mass on completions with high path norm and lowers the implied β. With 64 completions this is severe. Passing the exact path-norm law with β = 3.26 through the same smoothing returns 1.86. From raw counts the implied β is 3.09 (replicates 3.16, 3.02), against 3.26 measured (CI 2.77–3.96). The verdict stays BROKEN as registered; the raw estimate needs its own registered test.
- **Full margin is not better than half margin** (difference CI −0.08 to +0.11). At n = 6 the sharpness tracks the margin but the likelihood does not. Sampler noise (TV 0.23) may hide a gain; this is unresolved.
- **The two laws are complementary here.** An equal mixture in log space scores −0.811, with the weight cross-validated over tasks. So neither is the whole law.
