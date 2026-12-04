# Spike 120: Is cross-seed canonicity concentrated in the task-symmetric part of the hidden layer? (Synesism T4 bet B1)

**Date:** 2026-12-04 · **Status:** complete. Pre-registered in `00cfca9` and `424bdea`, before any code or run; scripts in `71ce310`; run 2026-12-04
**Follows:** Spike 103 (the first layer is partially canonical: privilege 0.049 over a random rotation, P227), Theorem 15 (orbit-constancy of circuit probabilities, P069) and the Curie bias (P070).
**Gaps:** A9 (what the hidden layer represents), A11 (shared geometry across learners).
**Joint with Synesism:** bet B1 in synesism-workshop `_reconciliation/semplex-synesism-2026-12-04.md`. Bruno accepted it on 2026-12-04. It is logged in `hott-ultimate/PREREGISTERED-PREDICTIONS.md` and `GENERATIVITY-LOG.md` (G-270).
**Code dependency:** reuses the Spike 36 net recipe (`experiments/spike36.py` `train`) at PR #16 commit `3a9319d`. The run script `experiments/spike120.py` is written after this commit and before any run.

## Why

Spike 103 measured how canonical a trained unit is *in total*. It did not ask *where* the canonicity sits.

Synesism's P1 (Unicity: indiscernibles are identical) makes a sharp claim. If two inputs are indiscernible to the task (exchanged by a symmetry g of the target), then any component of a representation that separates them carries no content of the task. That component should be arbitrary, so it varies across independently trained nets, while the g-invariant component is shared. The prediction is concentration: canonicity sits in the invariant subspace, and the complement is at the random-rotation level.

The expert default makes no such prediction. Convergence is attributed to shared data and geometry (Huh et al., *The Platonic Representation Hypothesis*, ICML 2024; de Varda et al., arXiv:2611.26920). Spike 103 found most cross-net agreement to be rotation-invariant geometry. Neither predicts a split by task symmetry.

## Design

**Tasks: 150 planted symmetric n = 6 tasks.** Spike 36's generator is kept, with two hidden units tied by an involution. Task generation uses `numpy.random.default_rng(12_000)` and rejection sampling.
- Draw an involution g of the cube {0,1}⁶:
  - a permutation π of the 6 coordinates with π² = id (identity allowed);
  - a flip mask ε with ε_i = ε_{π(i)};
  - g(x)_i = x_{π(i)} ⊕ ε_i, requiring g ≠ id.
- Draw w ∈ {−3…3}⁶, b ∈ {−6…6}, o ∈ {1, 2} and c ∈ {−4…2}. Set h₁(x) = [w·x + b ≥ 0], h₂ = h₁∘g and f(x) = [o·(h₁(x) + h₂(x)) + c ≥ 0]. f is g-invariant by construction.
- Accept f only if:
  - 16 ≤ |f⁻¹(1)| ≤ 48;
  - f is certified not a threshold function (`bounds.not_threshold_cert` plus `kernel_bounds.check_not_threshold`);
  - f is new;
  - g moves at least 32 inputs.
- **Seen set:** 48 of 64 inputs, uniform (`default_rng(12_001)`), as in Spike 36. Recorded per task:
  - the 16 held-out inputs;
  - their partner classes: **partner-seen** (gx ≠ x and gx seen), **partner-unseen** (gx ≠ x and gx held out) and **fixed** (gx = x).
- A task is kept only if it has ≥ 2 partner-seen and ≥ 2 partner-unseen held-out inputs. Generation stops at 150 kept tasks.

**Nets.**
- **Primary:** the Spike 36 recipe exactly (tanh, width 8, AdamW lr 0.03, wd 0.03, 3,000 steps, out scale 0.5), 4 seeds per task, seed base 12_010. Only nets that fit every seen input count.
- **Robustness arm:** ReLU, width 32, lr and out scale × √(8/32) (as Spike 108), seed base 12_020.

**Profiles.** A net's representation is its 64 × m matrix A of hidden activations on all 64 inputs (the post-activation values), centred over inputs. The same matrix is taken at initialisation (step 0).

**Projections.** These act on inputs, i.e. rows of A:
- (P_g A)(x) = ½(A(x) + A(gx)), the g-invariant part;
- (Q_g A) = A − P_g A, the anti-invariant part.

Both commute with any rotation of the unit axes (columns).

**Cross-seed canonicity score** (de Varda / Spike 103 style, but net-to-net). Take two fitted nets A and B of the same task and architecture, and a projection X ∈ {P_g, Q_g}.
- Units of A whose projected column has variance < 1e-6 are dropped.
- `native_X` = mean over A's remaining units i of max_j |corr((XA)_{·i}, (XB)_{·j})|.
- `rot_X` = the same with B replaced by B·R, R a Haar orthogonal m × m matrix, averaged over 20 draws (rng 12_030).
- `privilege_X` = native_X − rot_X.
- `D` = privilege_P − privilege_Q, the concentration.

All seed pairs are used in both orders (12 ordered pairs per task). The pair median is taken per task, then the median over tasks.

**Controls.**
- **Init:** the same scores on the two nets at initialisation.
- **Mismatched symmetry:** the same scores with g replaced by the involution g′ of the next task in the list (cyclic), applied to this task's nets.

## Hypotheses

Medians are over tasks, for the tanh-width-8 arm unless stated.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H120.1 | **(B1, the bet)** Canonicity is concentrated in the g-invariant part, and the anti-invariant part is at rotation level | median D ≥ 0.04 **and** median privilege_Q ≤ 0.01 | median D ≤ 0 **or** median privilege_Q ≥ 0.03 |
| H120.2 | The concentration is specific to the task's own symmetry | median (D − D with mismatched g′) ≥ 0.03 | ≤ 0 |
| H120.3 | The concentration is learned | median (D − D at init) ≥ 0.03 | ≤ 0 |
| H120.4 | It is not specific to tanh at width 8 | ReLU-width-32 arm: median D ≥ 0.04 and median privilege_Q ≤ 0.01 | median D ≤ 0 |

Anything else is *neither*. H120.1 decides the Synesism bet:
- held: a hit for B1;
- broken: a miss;
- neither: B1 stays open, and the report says what would decide it.

**Reported without a criterion:** native and rot in each subspace; fit rates; the number of units dropped by the variance floor; the distribution of D over tasks; |orbits| per task.

## Replication (pre-registered 2026-12-04, before any run; Bruno's decision)

The run above is **run 1**. **Run 2** repeats it exactly on a fresh batch:
- new tasks: generator rng 12_100 and seen-set rng 12_101, same rejection rules, 150 tasks, with no task identical to a run-1 task;
- new net seeds: base 12_110 (tanh) and 12_120 (ReLU);
- new rotation rng: 12_130.

Code and criteria are unchanged. Run 2 is executed whatever run 1's verdict was.

**Replication status of H120.1** (the Synesism bet B1):
- **replicated:** the same verdict (held, or broken) in both runs;
- **not replicated:** held in one run and broken in the other;
- **unsettled:** *neither* in at least one run.

Both runs' numbers are reported side by side; neither replaces the other.

## Results

`experiments/results/spike120.json`. Run 1 and run 2: 150 tasks each, every net fitted (tanh8 and relu32). Scripts committed in `71ce310`, before any run.

Medians over tasks of per-task medians over 12 ordered seed pairs:

| run, arm | D = priv_P − priv_Q | priv_P (invariant part) | priv_Q (anti-invariant part) | D − D(mismatched g′) | D − D(init) |
|---|---|---|---|---|---|
| 1, tanh8 | −0.012 | 0.056 | 0.068 | −0.006 | −0.012 |
| 1, relu32 | +0.000 | 0.057 | 0.057 | +0.005 | +0.009 |
| 2, tanh8 | −0.013 | 0.054 | 0.064 | −0.009 | −0.008 |
| 2, relu32 | −0.002 | 0.059 | 0.059 | +0.009 | +0.005 |

### Verdicts

| ID | Run 1 | Run 2 |
|---|---|---|
| H120.1 (B1) | **BROKEN**: D = −0.012 ≤ 0, and priv_Q = 0.068 ≥ 0.03 | **BROKEN**: D = −0.013, priv_Q = 0.064 |
| H120.2 | BROKEN (−0.006 ≤ 0) | BROKEN (−0.009) |
| H120.3 | BROKEN (−0.012 ≤ 0) | BROKEN (−0.008) |
| H120.4 | NEITHER (D = +0.0003: not ≤ 0 and not ≥ 0.04) | BROKEN (D = −0.002 ≤ 0) |

**Replication status of H120.1:** replicated (broken in both runs). **Synesism bet B1 (G-270): a replicated miss.**

### Reading

- Cross-seed canonicity is **not** concentrated in the task-symmetric part of the hidden code.
  - Both parts are canonical beyond a random rotation by about the same amount: 0.05–0.07 each, matching Spike 103's total of 0.049.
  - In tanh nets the anti-invariant part, the one that separates inputs the task cannot distinguish, is slightly *more* shared than the invariant part.
- The monist reading of P1 predicted the opposite: that the anti-invariant part carries no task content, so it is seed-arbitrary. It fails.
  - What independent learners share includes structure the task's symmetry does not fix.
  - The most plausible source is the shared input geometry and architecture: the same seen inputs and the same parametrisation, so the same inductive bias. This is the expert default named in the pre-registration.
- Nothing here is about P1 as a metaphysical principle. It refutes one operational reading of it: "what is shared across learners is exactly what the task's indiscernibility relation fixes".
