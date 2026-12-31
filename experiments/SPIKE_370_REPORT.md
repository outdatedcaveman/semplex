# Spike 370: is a trained net a random net conditioned on its margin? (zero fitted constants)

**Date:** 2026-12-31 · **Status:** pre-registered · **Follows:** Spikes 352/353 (P536/P537), 357 (P543), 223 (P353). **Gap:** U1.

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

(to be filled after the run)
