# Spike 121: Does Plato's-Key transfer split by symmetry partner? (Synesism T4 bet B2)

**Date:** 2026-12-04 · **Status:** complete. Pre-registered in `00cfca9` and `424bdea`, before any code or run; scripts in `71ce310`; run 2026-12-04
**Follows:** Spike 108 (Plato's Key reproduces on the atlas: rotation transfers the donor's answer on 0.71 of disagreement inputs against ≈0.5 controls; P232) and Spike 120 (same planted tasks).
**Gaps:** A11, A9.
**Joint with Synesism:** bet B2 in synesism-workshop `_reconciliation/semplex-synesism-2026-12-04.md`. Bruno accepted it on 2026-12-04. It is logged in `hott-ultimate/PREREGISTERED-PREDICTIONS.md` and `GENERATIVITY-LOG.md` (G-271).
**Code dependency:**
- the Spike 36 net recipe at PR #16 commit `3a9319d`;
- the Spike 108 transfer procedure (`experiments/spike108.py`: centred Procrustes plus a global norm-ratio scale, fitted on seen inputs; random and shuffled controls) at the same commit.

The run script `experiments/spike121.py` is written after this commit and before any run.

## Why

Spike 108 showed that two nets trained on the same data hold their hidden codes in one geometry up to a rotation. It did not ask *which* held-out answers that shared geometry carries.

Synesism's P2 (Coherence: an entity is fixed by its relations; formal home, Yoneda) and P1 (Unicity) predict the split. A held-out input x whose symmetry partner gx is labelled is fixed by its relations within the task: the shared structure determines it. A held-out input whose partner is also unlabelled is fixed by nothing the learners share. So the bet is that transfer succeeds on the first kind and is at control level on the second.

The expert default, and Spike 108's own caveat, predict otherwise. Transfer tracks shared geometry and the recipient's decision margin, not symmetry partnership (Huh et al. 2024; Spike 108 §Reading).

## Design

**Tasks and nets.** Identical to Spike 120:
- 150 planted g-invariant n = 6 tasks, 48 seen inputs;
- primary arm: tanh width 8, 4 seeds per task;
- robustness arm: ReLU width 32.

Spike 121 **reuses Spike 120's trained nets**. There is no new training.

**Pairs.** All ordered seed pairs (donor A, recipient B) within an arm and task: 12 per task.

**Transfer.**
- Fit the Spike 108 map from A's hidden activations to B's on the 48 seen inputs:
  - `rot`: centred Procrustes plus a global scale;
  - controls: `random` (a random semi-orthogonal map with the same scale) and `shuffled` (Procrustes on permuted pairs).
- On each held-out input where A and B disagree, feed A's mapped key to B's readout.
- **Transfer** = 1 if B now outputs A's answer.

**Strata.** Every held-out disagreement input gets:
- its partner class: **seen-partner** (gx ≠ x, gx seen), **unseen-partner** (gx ≠ x, gx held out) or **fixed** (gx = x; reported, not scored);
- the **recipient margin**: B's own |logit| at that input. Tercile cut points are computed once over all scored inputs of the arm.

Transfer rates are pooled over disagreement inputs within each stratum.

## Hypotheses

For the tanh-width-8 arm unless stated. T_s and T_u are the `rot` transfer rates on seen-partner and unseen-partner disagreement inputs; C_u is max(random, shuffled) on unseen-partner inputs.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H121.1 | **(B2, the bet)** Transfer splits by symmetry partner, and unseen-partner transfer is at control level | T_s − T_u ≥ 0.15 **and** T_u − C_u ≤ 0.05 | T_s − T_u ≤ 0 **or** T_u − C_u ≥ 0.15 |
| H121.2 | The split is not a margin artefact | in each recipient-margin tercile, (T_s − T_u) ≥ 0.10 | (T_s − T_u) ≤ 0 in at least 2 of 3 terciles |
| H121.3 | **Precondition:** nets complete the symmetry on seen-partner inputs | the fraction of fitted nets' held-out answers on seen-partner inputs that equal f is ≥ 0.75 | ≤ 0.55 |
| H121.4 | Not specific to tanh width 8 | ReLU-width-32 arm: T_s − T_u ≥ 0.15 and T_u − C_u ≤ 0.05 | T_s − T_u ≤ 0 |

Anything else is *neither*. H121.1 decides the Synesism bet, as in Spike 120:
- held: a hit for B2;
- broken: a miss;
- neither: open.

**Rule fixed in advance:** if H121.3 is broken, H121.1 is still reported but does not count for or against B2. The nets would not then carry the symmetry at all, so the split would test nothing about it.

If there are fewer than 100 disagreement inputs in either stratum, H121.1 is *neither* by rule, and the report gives the counts.

**Reported without a criterion:** the counts per stratum; the `fixed` stratum's rates; the `all held-out` rates (Spike 108's second column), by stratum.

## Replication (pre-registered 2026-12-04, before any run; Bruno's decision)

**Run 2** uses Spike 120's run-2 tasks and nets (generator rng 12_100, net seeds 12_110 / 12_120). Code and criteria are unchanged. Run 2 is executed whatever run 1's verdict was.

Replication status of H121.1 (the Synesism bet B2) uses the same rule as Spike 120:
- **replicated:** the same verdict in both runs;
- **not replicated:** held in one run and broken in the other;
- **unsettled:** *neither* in at least one run.

If H121.3 (the precondition) is broken in a run, B2 is void for that run. A void run can neither replicate nor contradict the other.

## Results

`experiments/results/spike121.json`. Spike 120's nets (all fitted), ordered pairs within each arm, rot / random / shuffled maps from Spike 108's code. Disagreement inputs, pooled:

| run, arm | seen-partner: n, T_s (rot) | unseen-partner: n, T_u (rot) | C_u = max(random, shuffled) | T_s − T_u | T_u − C_u | completion (H121.3) |
|---|---|---|---|---|---|---|
| 1, tanh8 | 1302, 0.738 | 392, 0.735 | 0.505 | +0.003 | +0.230 | 0.916 |
| 1, relu32 | 1036, 0.653 | 336, 0.693 | 0.536 | −0.041 | +0.158 | 0.908 |
| 2, tanh8 | 1302, 0.757 | 422, 0.777 | 0.519 | −0.020 | +0.258 | 0.907 |
| 2, relu32 | 974, 0.705 | 422, 0.654 | 0.521 | +0.051 | +0.133 | 0.909 |

Recipient-margin terciles of T_s − T_u (tanh8):
- run 1: +0.065, +0.071, −0.122;
- run 2: +0.026, +0.049, −0.127.

Fixed points (gx = x, not scored): 0.74 and 0.67.

### Verdicts

| ID | Run 1 | Run 2 |
|---|---|---|
| H121.1 (B2) | **BROKEN**: T_u − C_u = 0.230 ≥ 0.15 (gap +0.003) | **BROKEN**: T_u − C_u = 0.258, gap −0.020 ≤ 0 |
| H121.2 | NEITHER (one tercile ≤ 0, two in (0, 0.10)) | NEITHER |
| H121.3 (precondition) | HELD (0.916 ≥ 0.75) | HELD (0.907) |
| H121.4 | BROKEN (gap −0.041 ≤ 0) | NEITHER (gap +0.051; T_u − C_u = 0.133 > 0.05) |

The precondition held in both runs, so B2 is scored.

**Replication status of H121.1:** replicated (broken in both runs). **Synesism bet B2 (G-271): a replicated miss.**

### Reading

- Rotated-key transfer works as well on held-out inputs whose symmetry partner was **never labelled** (0.74–0.78) as on inputs whose partner was labelled (0.74–0.76). Both are far above the ≈0.5 controls.
- The networks *did* complete the symmetry: 91% of their answers on seen-partner inputs equal f.
- So the shared geometry carries the networks' held-out answers wherever they are. It does not carry them only where the task's relations fix them.
- The monist reading of P2 + P1 ("the shared structure carries exactly what relations fix") fails. The expert default ("transfer follows shared geometry") survives.
- The margin split shows no symmetry effect. If anything, the most confident third of recipients transfer *less* on seen-partner inputs.
