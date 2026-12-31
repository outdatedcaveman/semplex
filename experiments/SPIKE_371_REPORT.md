# Spike 371: the margin-conditioned prior, sampled where trained nets actually are

**Date:** 2026-12-31 · **Status:** answered (HELD ×4) · **Follows:** Spike 370 (P558), whose test at the trained margin had no data. Same conjecture, same prior-art note. **Gap:** U1.

**What is already known, disclosed.** Spike 370's post-hoc analysis found that conditioning at 0.25 and 0.5 of the trained margin beats the plain prior on the easier tasks. H371.1 is therefore not a blind prediction for small margins; it is untested at the trained margin and on the harder tasks. Fresh nets are used for scoring.

## Design

- **Nets.** As Spike 370, with 40 new seeds (38000). m = per-task median normalised margin (path norm) of seeds 0–19; scoring on seeds 20–39.
- **Sampler.** Subset simulation, per task: 4000 particles from the initialisation prior; the signed margin (min over seen cells of label-signed z, over PN) is raised level by level. Each level is the particles' median, capped at the next target λ·m. Survivors are resampled, then moved by 15 preconditioned Crank–Nicolson steps that leave the prior invariant and are accepted only above the level (step size adapted per task). Completions are counted over the last 5 steps at each target, λ ∈ {0.25, 0.5, 0.75, 1}, where the plain prior (λ = 0) is Spike 370's count of 3·10⁸ draws.
- **Two independent replicates.** Predictions use both.
- **Smoothing.** Counts are rescaled to 1000 per task, then add-one over 16.

## Gate (all required, else every hypothesis is NEITHER)

1. λ = 1 is reached on ≥ 180 of 200 tasks. Only reached tasks are scored, for every predictor alike.
2. Replicates agree at λ = 1: mean total-variation distance ≤ 0.20.
3. The sampler is right where it can be checked: at λ = 0.5, on tasks with ≥ 500 direct survivors in Spike 370 (using that spike's m), mean TV to the direct counts ≤ 0.10.

## Hypotheses (as Spike 370)

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H371.1 | Conditioning on the measured margin improves on the plain prior | ll(λ=1) − ll(0) ≥ 0.05 | ≤ 0 |
| H371.2 | It matches the four-constant law (held-out refit on the same nets) | ll(law) − ll(λ=1) ≤ 0.05 | > 0.10 |
| H371.3 | It accounts for the essential-variable razor | θ_nv ratio (margin / prior) ≤ ½ | ≥ 1 |
| H371.4 | More margin is better all the way up | ll rises at every step of λ = 0, 0.25, 0.5, 0.75, 1 | ll(1) < ll(0.5) |

Outcomes between the bounds are NEITHER. **Kill rule:** with the gate met, a broken H371.1 drops the conjecture.

## Results

Run on 2026-12-31 from the pre-registration commit (88e7c93). Results: `experiments/results/spike371.json`; raw counts in `experiments/results/spike371_raw/`.

**Gate met.** λ = 1 reached on 200 of 200 tasks; replicate TV at λ = 1 is 0.139 (≤ 0.20); against direct counts, mean TV 0.016 on 15 tasks (≤ 0.10). The conditioned event has median prior probability e^(−34.7).

| λ (share of the trained margin) | 0 (prior) | 0.25 | 0.5 | 0.75 | **1** |
|---|---|---|---|---|---|
| log-likelihood per run, nothing fitted | −1.723 | −1.513 | −1.365 | −1.240 | **−1.209** |

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H371.1 | **HELD** | +0.515 (95 % CI 0.431–0.601) | ≥ 0.05 |
| H371.2 | **HELD** | law − conditioned prior = −0.430 (the prior wins) | ≤ 0.05 |
| H371.3 | **HELD** | θ_nv ratio −0.15 (2.40 → −0.36) | ≤ ½ |
| H371.4 | **HELD** | rises at every step | monotone |

## Post hoc checks (not verdicts; `research/checks/spike371_posthoc.py`)

**The registered reference law was the wrong one.** H371.2 compared with P537's TV law. P346's path-norm law, exp(−β·PN), was in the register all along and is far better with one constant. Same nets, held out:

| predictor | fitted constants | log-likelihood per run | per-cell agreement |
|---|---|---|---|
| plain prior | 0 | −1.723 | 0.787 |
| TV law (P537) | 4 | −1.639 | – |
| **margin-conditioned prior** | **0** | **−1.209** | **0.850** |
| path-norm law (P346) | 1 | −1.153 | 0.861 |
| margin prior + path norm | 2 | −1.108 | – |
| 20 other seeds of the same task (ceiling) | – | −1.084 | 0.900 |

The margin prior is close to the path-norm law but does not beat it: difference −0.058 (95 % CI −0.129 to +0.009).

**It predicts the path-norm law's constant.** Fitting exp(−β·PN) to the margin prior's own probabilities, without using trained nets' completions, gives β = 1.43, 1.70, 2.00, 2.38, **2.88** at λ = 0 … 1. Trained nets give 3.16 (95 % CI 2.95–3.40). So 91 % of a constant that three earlier derivations failed to explain; just outside the interval.

**The essential-variable razor was a stand-in for path norm.** With PN in the law, θ_nv on trained nets drops from 3.33 (alone) to 0.07 and adds nothing held out. The margin prior reproduces it too: 3.34 alone.

## What this means

- **At n = 4, under this recipe, a trained net's choice among completions is close to that of a random net conditioned on fitting the data with the trained net's margin.** Nothing is fitted; the one input, m, is measured on seen cells of other nets.
- **Two laws become one.** Conditioning on a margin explains why selection is exponential in path norm and gives nearly the right rate.
- **What is left:** 0.125 nats to the seed ceiling, of which path norm recovers part. The remaining bias is towards lower path norm than the conditioned prior.
- **Limits.** One architecture, n = 4, Adam with weight decay. m is measured per task, not predicted. The conjecture's ingredients are known in the literature (see Spike 370's note); no paper was read in full. The path-norm comparisons are post hoc.
