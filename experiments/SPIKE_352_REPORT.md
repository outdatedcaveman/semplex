# Spike 352: is the essential-variable razor already in the prior?

**Date:** 2026-12-30 · **Status:** answered (HELD ×1, NEITHER ×1, BROKEN ×1) · **Follows:** Spike 348 (P529: nets pay about 3 nats per extra essential variable) and Spike 350 (P532: a rich-regime term that fades under laziness); proposal "derive θ_nv from prior volume".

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

Run on 2026-12-30, from the commit pre-registering this report (abf4419). 2·10⁷ prior samples cover 36,844 distinct functions. Results file: `experiments/results/spike352.json`; the prior counts are in `experiments/results/spike352_prior.npy`.

| quantity | prior (init distribution) | trained nets (Spike 139) |
|---|---|---|
| β (cost) | 1.01 | 1.73 |
| κ (kernel) | 0.57 | 0.63 |
| θ_nv (essential variables) | 0.65 | 3.14 |

**Held-out log-likelihood of the trained nets' completions (nats/run):**

| uniform | M2 (cost) | M4 (cost + kernel) | V (+ essential variables) | plug-in prior posterior (no fitting) |
|---|---|---|---|---|
| -2.773 | -2.329 | -2.182 | -2.084 | **-1.806** |

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H352.1 | **NEITHER** | θ_nv(prior) = 0.65 > 0, but its held-out gain on prior pseudo-counts is 0.0056 | held: > 0 and gain ≥ 0.02; broken: ≤ 0 |
| H352.2 | **BROKEN** | θ_nv(prior)/θ_nv(trained) = 0.208 | held: [⅔, 1.5]; broken: < 0.5 |
| H352.3 | **HELD** | plug-in prior -1.806 against M2 -2.329 | ≥ M2 |

## What this means

- **Prior volume is the best predictor of trained completions measured in this series.**
  - The plug-in prior posterior, with no parameter fitted to net data, beats every fitted log-linear law: by 0.28 nats/run over cost + kernel + essential variables, and by 0.52 over cost alone.
  - So the 3-feature Gibbs law (P340, P529) is a coarse summary of the prior's volume landscape, not the whole of it.
  - This is direct support for the volume hypothesis at n = 4: completions are chosen roughly in proportion to prior mass, as the razor law assumes.
- **But training sharpens the razor about fivefold.**
  - The prior's essential-variable term is only 0.65 nats per variable, against 3.14 after training; its cost term is 1.01 against 1.73.
  - The prior has the right shape but the trained law is a tempered version of it, with temperature below 1 on the simplicity features.
  - This matches Spike 211's finding that the cost share rises with training time, and Spike 350's finding that laziness (staying near the prior) shrinks θ_nv.
- **Reading.** Trained completion ≈ prior posterior, raised to a power > 1 along the simplicity directions. The obvious next test, not registered here, is to fit a single tempering exponent T in P_trained ∝ P_prior^T and check whether one T explains both the β and the θ_nv sharpening.
- **Caveats.** Add-one smoothing affects rare completions. A single architecture at n = 4. The pseudo-count scale (10 per task) affects H352.1's gain but not θ_nv.

