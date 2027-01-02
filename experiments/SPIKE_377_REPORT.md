# Spike 377: does the path-norm law survive label noise when there is a rule to recover?

**Date:** 2027-01-02 · **Status:** pre-registered · **Follows:** Spikes 46 (P157), 218 (P348), 372 (P561). **Gap:** A13 (its registered closing condition is H377.1 and H377.2 together).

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

(to be filled after the run)
