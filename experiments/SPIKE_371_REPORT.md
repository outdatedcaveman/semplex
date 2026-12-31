# Spike 371: the margin-conditioned prior, sampled where trained nets actually are

**Date:** 2026-12-31 · **Status:** pre-registered · **Follows:** Spike 370 (P558), whose test at the trained margin had no data. Same conjecture, same prior-art note. **Gap:** U1.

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

(to be filled after the run)
