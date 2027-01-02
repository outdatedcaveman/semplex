# Spike 377: does the path-norm law survive label noise when there is a rule to recover?

**Date:** 2027-01-02 · **Status:** answered (HELD ×1, NEITHER ×2, BROKEN ×1) · **Follows:** Spikes 46 (P157), 218 (P348), 372 (P561). **Gap:** A13 (its registered closing condition is H377.1 and H377.2 together).

At n = 4 a flipped label is just a new task (P557), so closing A8 said little about noise. At n = 6 a two-unit rule with 58 of 64 cells seen stays recognisable after a few flips, and a net that fits the flips has to choose between extending the rule and extending the exceptions.

**Searches (AGENTS rule 9).** As Spike 376. Closest known: Harel et al. (arXiv:2410.19092) and Manoj & Srebro (arXiv:2302.07263), both read for Spike 46. No novelty is claimed.

## Design

- **Tasks.** 30 fresh targets from Spike 46's generator (two-unit threshold circuits, certified not threshold, none shared with it); 58 cells seen, 6 held, 64 completions. The first d ∈ {2, 5, 8} cells of a fixed random order of seen cells are flipped. 90 tasks.
- **Nets.** Spike 139's recipe, width 8, 20 seeds; only nets fitting every seen label, flips included, are scored. What unfitted nets do is **not** tested here.
- **Law.** P ∝ exp(−3.2557·PN), β frozen at n = 4. PN by Spike 218's LP on all 64 cells, for all 5,760 completions.
- **Plain prior.** Random width-8 nets conditioned on fitting the noisy labels, by subset simulation to margin 0; two replicates of 2000 particles, pooled.
- **Agreement.** Per held cell, between each net and the sign of the law's (or prior's) marginal probability.
- **Gate for H377.2 only.** The prior is reached in both replicates on ≥ 24 of 30 tasks at every dose, and both predictors are compared on those tasks. If missed, H377.2 is NEITHER.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H377.1 | The frozen law agrees with nets under noise | ≥ 0.85 per held cell at every dose | < 0.75 at any |
| H377.2 | It beats the plain prior | agreement gain ≥ 0.05 at every dose | ≤ 0 at any |
| H377.3 | The same β applies | refitted β / 3.2557 in [0.80, 1.25] at every dose | outside [0.60, 1.67] at any |
| H377.4 | It predicts how much of the clean rule nets recover | expected clean accuracy within 0.03 of the nets' at every dose | off by > 0.08 at any |

Outcomes between the bounds are NEITHER. The plain prior already reached 0.917 agreement on clean n = 6 tasks (Spike 374), so H377.2 is a hard bar. Also reported: seed-to-seed agreement (ceiling), kernel agreement and accuracy, log-likelihoods.

## Results

Run from the pre-registration commit (91873eb). `experiments/results/spike377.json`. **Gate met:** the prior was reached on 30/30 tasks at every dose, but its replicates differ a lot (TV 0.31, 0.50, 0.70), so the prior column is noisy.

| flips (of 58) | fit | law agrees | prior agrees | 10 other seeds | two single nets | kernel agrees | law, nats | prior, nats | β refitted | nets' clean accuracy | law's | prior's |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 0.98 | 0.865 | 0.866 | 0.881 | 0.857 | 0.755 | -1.90 | -1.77 | 2.36 | 0.787 | 0.781 | 0.762 |
| 5 | 0.96 | 0.795 | 0.805 | 0.801 | 0.777 | 0.709 | -2.67 | -2.67 | 2.16 | 0.728 | 0.730 | 0.706 |
| 8 | 0.96 | 0.778 | 0.763 | 0.832 | 0.772 | 0.647 | -2.89 | -3.24 | 2.19 | 0.709 | 0.710 | 0.675 |

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H377.1 | **NEITHER** | smallest agreement 0.778 | held ≥ 0.85; broken < 0.75 |
| H377.2 | **BROKEN** | gains −0.001, −0.010, +0.015 | held ≥ 0.05; broken ≤ 0 at any |
| H377.3 | **NEITHER** | β ratio 0.73, 0.66, 0.67 | held in [0.80, 1.25]; broken outside [0.60, 1.67] |
| H377.4 | **HELD** | largest error 0.006 | ≤ 0.03 |

## Post hoc (not verdicts; `research/checks/spike377_posthoc.py`)

- **The 0.85 bar looks out of reach at 5 and 8 flips.** Ten other trained nets, pooled, agree with a net only 0.80 and 0.83 of the time; two single nets 0.78 and 0.77.
- **H377.4 is a weak success.** The plain prior misses by at most 0.034, just over the bar. Per task, both predictors are off by 0.05–0.08.
- **Selection is less sharp under noise.** β falls from 3.26 (clean, Spike 374) to about 2.2.

## What this means

Under noise the path-norm law still describes nets about as well as other nets do at 2 and 5 flips, but it no longer adds anything over the plain prior in agreement, and its constant changes. **A13 does not close.**
