# Spike 369: the noise-transfer result on fresh tasks, with heavier noise and an honest ceiling

**Date:** 2026-12-31 · **Status:** pre-registered · **Follows:** Spike 367 (P555). **Gap:** A8.

**What Spike 367 left weak.**
- Its noisy tasks were the same 200 tasks the law had been fitted on, with 1–2 labels flipped.
- Its seed ceiling (0.91) was computed in-sample, from the same ten nets it was scored on, so it was too high.
- Its ceiling was added after the run.

**On the bar.** A8's registered closure bar (absolute agreement ≥ 0.85) is kept as it is. A ceiling-relative measure is added beside it. On Spike 367's numbers the relative score is about 0.80, so the relative bar of 0.85 used here is one the earlier data would have missed.

**Prior art (AGENTS rule 9).** Shared mind and library unreachable this round; no novelty is claimed.

## Design

- **Fresh tasks.** 100 cost-3 and 100 cost-4 functions, none of them a Spike 139 target, seed 36900; 12 seen cells each.
- **Noise.** k = 0, 1, 2, 4 and 6 of the 12 seen labels flipped (nested, one random order per task). At k = 6 the seen labels carry little of the original rule.
- **Nets.** Spike 139's recipe (`S36.train`), 40 seeds per task and k, seeds 36910 + k.
- **Law.** The TV law fitted once on Spike 139's clean nets, never refitted.
- **Scoring.** Seeds 20–39 only, for every predictor. The ceiling predictor is the per-cell majority of seeds 0–19 (ties → 1), so it is out of sample.
- **Relative score.** (law − 0.5) / (ceiling − 0.5).
- **Transfer gap.** Held-out (even/odd tasks) log-likelihood of the law refitted on these rows, minus the clean law's plug-in log-likelihood, nats per run, on all seeds.

## Hypotheses (all judged over k = 1, 2, 4, 6)

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H369.1 | Transfer without refitting survives fresh tasks and heavy noise | gap ≤ 0.10 at every k | gap > 0.30 at any k |
| H369.2 | The law reaches most of the attainable agreement | relative score ≥ 0.85 at every k | < 0.70 at any k |
| H369.3 | A8's absolute bar | law agreement ≥ 0.85 at every k | < 0.75 at any k |
| H369.4 | The law beats circuit and kernel | margin ≥ 0.03 at every k | ≤ 0 at any k |

Outcomes between the bounds are NEITHER. n = 5 is not attempted: there is no exact cost table for its 2³² functions, and the prior cannot be estimated by sampling there.

## Results

(to be filled after the run)
