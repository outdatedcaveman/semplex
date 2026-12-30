# Spike 352: is the essential-variable razor already in the prior?

**Date:** 2026-12-30 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 348 (P529: nets pay about 3 nats per extra essential variable) and Spike 350 (P532: a rich-regime term that fades under laziness); proposal "derive θ_nv from prior volume".

## Question

The razor law is a statement about prior volume. If the essential-variable term in nets' completions is the razor law at work, the network family's own prior should already carry it.

The prior here is Spike 139's architecture at its initialisation distribution. Its completion distribution for each task is P(g | seen) ∝ P(g), the prior mass of g. This spike asks:
- whether that Bayesian completion law has an essential-variable term;
- whether the term has the size the trained nets show;
- whether the plug-in prior posterior predicts what the trained nets actually do.

## Design

- **Prior.** 2·10⁷ networks: tanh, width 8, inputs in {−1, 1}^4. W1, b1, W2 are N(0, 0.5²) and b2 = 0, exactly Spike 139's initialisation. The output is [z ≥ 0].
  - This gives prior frequencies of all 2^16 functions, with the bit order of Spikes 139/210.
  - Sanity check before registration (not a test cell): 2·10⁵ samples take 0.4 s per 10⁵ and give 7,899 distinct functions.
- **Tasks.** Spike 348's rows, i.e. Spike 139's 200 tasks with 16 completions each. Features C, K and nv as in Spikes 348 and 350.
- **Prior completion law.** p(g) ∝ count(g) + 1 (add-one smoothing), used as 10 pseudo-runs per task. Log-linear models M4 and V are fitted to it exactly as to net counts.
- **Trained reference.** The same model V fitted on all tasks to Spike 139's net counts.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H352.1 | The prior carries an essential-variable razor | θ_nv(prior) > 0 and its held-out gain (V − M4, on prior pseudo-counts) ≥ 0.02 nats/run | θ_nv(prior) ≤ 0 |
| H352.2 | The prior accounts for the trained razor's size | θ_nv(prior)/θ_nv(trained) ∈ [⅔, 1.5] | ratio < 0.5 or > 2 |
| H352.3 | The plug-in prior predicts trained completions | log-likelihood per net run of the plug-in prior posterior ≥ held-out ll of the fitted cost-only Gibbs law M2 (Spike 210: −2.329) | ≤ uniform (−2.773) |

Outcomes between the bounds are NEITHER.

## Results

(to be filled after the run)
