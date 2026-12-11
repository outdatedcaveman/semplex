# Spike 221: One β across optimiser, width and activation, with the kernel term returning only when training is lazy

**Date:** 2026-12-11 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 217 (P346): the selection law is P(f) ∝ exp(−β·PN(f)), with PN the exact ℓ₁ path norm and β = 3.2557 fitted on Adam-tanh nets at n = 4;
- Spike 218 (P348): prospective at n = 6;
- Spikes 214 and 215 (P344, P345): GD nets across α and width.

**Gaps:** U1, E2.

## Why this test

A unified law needs one sharpness across training methods. The dictionary picture also makes a prediction about laziness: the path norm is the cost in the *rich* regime, so the kernel term should carry information only for lazy nets.

## Design

- **Tasks and candidates.** Spike 139's 200 tasks at n = 4, the 16 candidate completions per task, Spike 217's tanh-dictionary PN (`spike217_raw/pn.json`) and Spike 210's kernel distance K.
- **β** = 3.2557 frozen (P346/P348).
- **Net sets.** No new training except for ReLU:
  - S1–S5: Spike 215's GD nets at α = 1, widths 4, 8, 16, 32, 64;
  - S6: Spike 214's GD α = 1, width 32. This overlaps S4 in recipe, but the seed differs.
  - L3, L10, L30: Spike 214's GD nets at α = 3, 10, 30 (lazier);
  - R: **new** Adam ReLU nets, trained with `spike36.train(4, tasks, "relu", 10 seeds, width 8, lr 0.03, out 0.5, seed 22_110)`. Their PN uses a ReLU dictionary: the same 2,000 directions × 4 scales, ReLU(r·⟨u, x̃⟩), cost r.
- **Per set:**
  - ll_frozen = log-likelihood per run of exp(−3.2557·PN);
  - ll_refit = the same with β refitted (MLE on all tasks of the set);
  - β_refit;
  - gain_K = ll(PN + K refitted) − ll(PN refitted).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H221.1 | The frozen β transfers across optimiser and width | ll_refit − ll_frozen ≤ 0.10 in ≥ 5 of S1–S6 | in ≤ 2 |
| H221.2 | β is one constant across optimiser and width | max/min of β_refit over S1–S6 ≤ 1.5 | > 2.5 |
| H221.3 | The law holds with ReLU when PN uses the ReLU dictionary | on R: ll(PN, refit) − ll(circuit + kernel, refit) ≥ 0.5 | ≤ 0 |
| H221.4 | The kernel term returns only when training is lazy | gain_K at α = 30 ≥ 0.10 and gain_K at α = 1 (S6) < 0.05 | gain_K(α = 30) ≤ gain_K(α = 1) |

Anything between the two bounds is NEITHER. Verdicts compare values rounded to 6 decimals.

## Bug fixed before any verdict

The first `analyse` crashed while serialising: `n_transfer_ok` was a numpy int64. It is now cast to int. No result had been written or seen.
