# Spike 224: Is β the inverse temperature of an annealed sampler, one curve in training progress for GD and Adam?

**Date:** 2026-12-11 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 211 (P341): the cost share rises over training;
- Spike 221 (P351): one β ≈ 3.3 at convergence across optimisers;
- Spikes 222 and 223 (P352, P353): the init-measure and margin derivations refuted.

**Theory:** `research/PATH_FORWARD_2026-12-11.md` §1, hypothesis A1, after Nitanda's slowly annealed Langevin dynamics (JNNS 33:143): training tracks a Gibbs target whose inverse temperature grows as the dynamics anneals. **Gaps:** U1, E2.

## Design

- **Tasks.** Spike 139's 200 tasks at n = 4, 10 seeds each.
- **Two optimisers**, same network (tanh, width 32, rich, readout std 0.5, centred output):
  - GD at lr 0.3 (Spike 215's trainer);
  - Adam at lr 0.03 (β₁ 0.9, β₂ 0.999), no weight decay.
- **Checkpoints.** Completions are saved at steps 25, 50, 100, 200, 400, 800, 1600 and 4000.
- **Progress variable** L(t): the mean logistic loss on the seen inputs, over all nets at the checkpoint.
- **β(t).** At each checkpoint with ≥ 50% of nets fitted, β is fitted (exp(−β·PN), Spike 217's tanh-dictionary path norms) on the fitted nets.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H224.1 | β grows as training anneals | Spearman ρ(step, β) ≥ 0.9 for both optimisers | ρ ≤ 0 for either |
| H224.2 | One curve in training progress: GD and Adam collapse when β is plotted against L | For each Adam checkpoint whose L lies within GD's range, interpolate GD's β at that L (linear in log L); mean \|β_Adam − β_GD(L)\| / β_GD(L) ≤ 0.15 | > 0.40 |
| H224.3 | The end point is the universal constant | final β within 20% of 3.3 for both | either outside 40% |

Anything between the two bounds is NEITHER. Values are rounded to 6 decimals before comparison. If fewer than 3 checkpoints are usable per optimiser, H224.1 and H224.2 are NO VERDICT.
