# Spike 104: Epiplexity as an atlas coordinate, and as the account of the kernel-like real datasets

**Date:** 2026-12-03 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 101 (Breast Cancer and Diabetes stayed kernel-like). **Gaps:** A12 (an information coordinate for the atlas) and A2. **Source:** Finzi et al., *From Entropy to Epiplexity*, arXiv:2601.03220.

## Design

- **Estimator.** Prequential epiplexity S: the sum over an online stream of (online loss − the final model's loss on the same example), in nats.
  - Time-bounded entropy H: the final model's total loss on the stream.
  - Learner: online (batch 1) Adam, lr 0.01, two-layer tanh width 8, 3,000 steps, 5 seeds; medians over seeds. One fixed learner and budget, as the source recommends for ranking.
- **Arm A (atlas).** Every NPN class representative of the 4-input atlas (`cerp.atlas`, 222 classes minus the two constants). Inputs are uniform on the 16 points; labels are exact. Cost is the minimum neuron count `hi` (1, 3, 4 or 5).
- **Arm B (real).** The six Spike 101 datasets, using rows rather than cells: the 6 binarised features → label, rows sampled with replacement. Structural fraction = S / (S + H).

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H104.1 | Epiplexity tracks minimum circuit cost | Spearman(S, cost) ≥ 0.5 | ≤ 0.2 |
| H104.2 | …beyond label balance | partial Spearman, rank-residualised on \|#ones − 8\| ≥ 0.4 | ≤ 0.1 |
| H104.3 | The kernel-like datasets carry the least structure | Breast Cancer and Diabetes have the two lowest structural fractions | neither is among the lowest three |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
