# Spike 370: is a trained net a random net conditioned on its margin? (zero fitted constants)

**Date:** 2026-12-31 · **Status:** answered (BROKEN ×4 by the letter; the test had no data at λ = 1) · **Follows:** Spikes 352/353 (P536/P537), 357 (P543), 223 (P353). **Gap:** U1.

## Conjecture

P(completion | task) = Pr(a random initialised net computes it | the net fits the seen cells with normalised margin ≥ m), with m **measured** from trained nets on seen cells. This would replace the four fitted constants (T, β, κ, θ_nv) of P537.

**Kill rule, fixed now:** if H370.1 is broken, the conjecture is dropped in this form.

**An earlier margin route failed.** P353 refuted selection by exp(+β′/PN), a function of each completion's *best attainable* margin. This conjecture uses the *volume* of nets above a margin, which is a different quantity, but the failure is a reason for doubt.

**Prior art (AGENTS rule 9).** Shared mind and library unreachable; two web searches, read as excerpts only, no paper read in full:
- Farhang, Bernstein et al., ICML 2022, use normalised margin as a control on function posteriors, and report that matching margin did not close the gap between random sampling and training. That is evidence against this conjecture.
- Peleg & Hein, arXiv:2407.03848, attribute the gap between SGD and guess-and-check to SGD's larger margins.
- Mingard et al. 2021: P_SGD ≈ P_B.
The idea is therefore not claimed as new. The exact-atlas test is what is being added.

## Design

- **Nets.** Spike 139's 200 tasks and recipe (`S36.train`: Adam, wd 0.03, 3000 steps), 40 fresh seeds (37000), weights kept.
- **Normalised margin.** μ = min over seen cells of |z| / PN, with PN = Σ_h |W2_h|(Σ_i|W1_hi| + |b1_h|) + |b2|. PN is the primary norm because P346 found path norm to be the selection energy.
- **m.** For each task, the median μ of seeds 0–19. All predictions are scored on seeds 20–39.
- **Random nets.** 3·10⁸ draws from the initialisation of Spike 352 (b2 = 0). For each task, the completion counts among draws that fit the seen cells with μ ≥ λ·m, for λ ∈ {0, 0.25, 0.5, 0.75, 1, 1.25, 1.5}. λ = 0 is the plain prior; **λ = 1 is the prediction**. Add-one smoothing over the 16 completions.
- **Score.** Log-likelihood per net run, nothing fitted.
- **Reference law.** P537's TV law, held-out (even/odd tasks), refitted on the same nets.
- **Secondary (descriptive).** The same with min |z| / ‖w‖₂² as the normalised margin.

**Feasibility pilot, disclosed.** Before registration, 20 of the tasks were used to compare the *seen-cell* margins of trained and random fitting nets: about 2.5 % of random fitters exceed the trained median by PN, 0.15 % by ‖w‖₂². No held-out quantity was read.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H370.1 | Conditioning on the measured margin improves on the plain prior | ll(λ=1) − ll(λ=0) ≥ 0.05 | ≤ 0 |
| H370.2 | It matches the four-constant law | ll(law) − ll(λ=1) ≤ 0.05 | > 0.10 |
| H370.3 | It accounts for the essential-variable razor | θ_nv, refitted with log P(λ=1) in place of the log prior, is ≤ ½ of θ_nv with the prior | ≥ θ_nv with the prior |
| H370.4 | The measured margin is the right one | the best λ on the grid is in [0.75, 1.25] | best λ ≤ 0.25 |

Outcomes between the bounds are NEITHER.

## Results

Run on 2026-12-31 from the pre-registration commit (70acc23). Results: `experiments/results/spike370.json`.

| λ | 0 (prior) | 0.25 | 0.5 | 0.75 | 1 |
|---|---|---|---|---|---|
| surviving random nets per task (mean) | 47,144 | 3,222 | 99 | 1 | **0** |
| log-likelihood per run | −1.674 | −1.787 | −2.216 | −2.591 | −2.773 (= uniform) |

Four-constant law, held out: −1.568.

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H370.1 | **BROKEN** | −1.098 | broken ≤ 0 |
| H370.2 | **BROKEN** | 1.204 | broken > 0.10 |
| H370.3 | **BROKEN** | ratio 1.23 | broken ≥ 1 |
| H370.4 | **BROKEN** | best λ = 0 | broken ≤ 0.25 |

**These verdicts carry no information about the conjecture.** Not one of 3·10⁸ random nets reached its own task's trained margin, so the λ = 1 "prediction" is add-one smoothing of empty counts, i.e. the uniform distribution. The design had no gate on survivors; it should have.

**The cause was a pilot error.** The disclosed pilot pooled margins across tasks and compared them with one pooled median, which mixed easy tasks' random nets with hard tasks' trained nets (2.5 %). Within tasks the fraction is 0. The sampler itself was rechecked and is correct.

**One thing this does establish:** at this task size, trained nets have margins far outside what the initialisation produces.

## Post hoc (not a verdict)

`research/checks/spike370_posthoc.py`: only tasks with ≥ 100 survivors at a given λ, against the plain prior subsampled to the same number of nets.

| condition | tasks | conditioned − prior, nats/run (95 % CI) | mean essential variables: prior → conditioned (trained) |
|---|---|---|---|
| path norm, λ = 0.25 | 69 | +0.137 (0.108–0.167) | 3.894 → 3.864 (3.822) |
| path norm, λ = 0.5 | 26 | +0.418 (0.317–0.518) | 3.732 → 3.610 (3.581) |
| ‖w‖₂², λ = 0.25 | 31 | +0.287 (0.222–0.354) | 3.774 → 3.694 (3.637) |

Conditioning on margin moves the prior towards trained nets, more so at larger margins. These are the tasks where random nets fit most easily, chosen after seeing the failure, so this is a lead and not evidence for the conjecture.

## The kill rule

By its letter it fired. It was written to stop the idea if conditioning did not help, and that was never tested. **It is overridden here, openly:** Spike 371 repeats the test with a sampler that reaches the trained margin, a survivor gate and the same hypotheses. If H371.1 is broken there with the gate met, the conjecture is dropped.
