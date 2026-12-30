# Spike 349: a margin-capped loss as a razor knob, or inherited initialisation?

**Date:** 2026-12-30 · **Status:** answered (BROKEN ×2, NEITHER ×1, HELD ×1) · **Follows:** Spike 342 (P524; its caveat that, without weight decay, gradient descent keeps the initialisation outside the data span) and the 2026-12-30 reference round (Anselmi, arXiv:2611.38168, the RDZ scale-capped loss); proposal (a) in `research/RAZOR_LAW.md`.

## Question and its honest status

Proposal (a) said that a margin-capped loss "should" put less weight on irrelevant inputs. That is **not** a consequence of Theorem 18. A threshold unit is scale-invariant, and its slack condition ‖v‖_p ≤ margin only compares the irrelevant weights with the margin. So two readings compete, and they predict opposite signs.

- **Capped-loss razor (the proposal).** Under CE the margin grows without bound, while a capped loss stops at margin 1. This reading holds that the capped stopping point sits in the narrow-slack regime, so hinge should give a *lower* noise share.
- **Inherited initialisation (Spike 342's caveat).** Without weight decay, components of the initialisation outside the span of the 60 training points persist.
  - CE keeps growing the in-span part, so the noise share should *fall* with training time.
  - Hinge stops once the margins reach 1, so it keeps more of the random initial geometry and should give a *higher* noise share.

A weight-decay arm (λ = 10⁻², so the initialisation decays by e⁻⁸ over the run) removes the initialisation. There the loss type should matter much less.

## Design

- Data: Spikes 337/341/342 (breast cancer, 60 training points, the same 6 splits and noise features), u ∈ {0, 300}.
- Full-batch gradient descent: learning rate 0.05, 8000 steps, 5 N(0,1) initialisations per split, so 30 runs per cell.
- Models: depth 1 (θ = w) and diagonal depth 2 (θ_j = w_{j1}·w_{j2}).
- Losses:
  - CE (logistic);
  - hinge with margin 1. Its subgradient vanishes once y·x·θ ≥ 1; this is the cap.
- Weight decay: λ ∈ {0, 10⁻²}, applied as λ‖P‖² on the raw parameters.
- Recorded: the noise share of ‖θ‖² (the coordinates of the 300 noise features) and test accuracy at steps 1000, 2000, 4000 and 8000, plus training accuracy at the end.
- Check before registration (not a test cell): one diagonal-2 hinge run at u = 300 takes 6.7 s, is finite and reaches training accuracy 1.0.

## Hypotheses (u = 300, step 8000)

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H349.1 | Capped-loss razor: hinge puts less weight on noise than CE (λ = 0) | share(hinge) < share(CE) for both depth 1 and diag 2 | share(hinge) > share(CE) for both |
| H349.2 | Inherited initialisation: under CE (depth 1, λ = 0) the noise share falls with training | it falls at every checkpoint, by ≥ 0.02 in total | share(8000) > share(1000) |
| H349.3 | With the initialisation decayed away, the loss type matters little | \|share(hinge) − share(CE)\| ≤ 0.05 for depth 1 at λ = 10⁻² | > 0.05 |
| H349.4 | Noise share predicts accuracy | for both models at λ = 0, the loss with the lower noise share has the higher test accuracy | otherwise |

Outcomes between the bounds of H349.1 and H349.2 are NEITHER.

H349.1 and the inherited-initialisation reading predict opposite signs. Whichever way the λ = 0 comparison goes, one of the two readings loses.

## Results

Run on 2026-12-30, from the commit pre-registering this report (1525679). There are 30 runs per cell, and every cell reaches training accuracy ≥ 0.99. Results file: `experiments/results/spike349.json`. The run finished just before a worker restart; the analysis was done afterwards from the saved file.

| model | loss | acc u=0, λ=0 | acc u=300, λ=0 | noise share, λ=0 | acc u=0, λ=10⁻² | acc u=300, λ=10⁻² | noise share, λ=10⁻² |
|---|---|---|---|---|---|---|---|
| depth1 | ce | 0.961 | 0.690 | 0.873 | 0.971 | 0.896 | 0.604 |
| depth1 | hinge | 0.937 | 0.662 | 0.884 | 0.960 | 0.890 | 0.660 |
| diag2 | ce | 0.958 | 0.708 | 0.816 | 0.959 | 0.927 | 0.133 |
| diag2 | hinge | 0.944 | 0.667 | 0.849 | 0.964 | 0.904 | 0.298 |

CE, depth 1, λ = 0: the noise share at steps 1000, 2000, 4000 and 8000 is 0.8775, 0.8762, 0.8749, 0.8734.

**Verdicts:**

| ID | Verdict | Measured | Criterion |
|---|---|---|---|
| H349.1 | **BROKEN** | hinge > CE noise share for both models: 0.884 vs 0.873 (depth 1), 0.849 vs 0.816 (diag 2) | held: hinge < CE for both |
| H349.2 | **NEITHER** | falls at every checkpoint, but by only 0.0041 in total | held: ≥ 0.02; broken: rises |
| H349.3 | **BROKEN** | at λ = 10⁻², \|hinge − CE\| = 0.0558 (depth 1), still hinge higher | ≤ 0.05 |
| H349.4 | **HELD** | at λ = 0 the lower-share loss (CE) has the higher accuracy for both models: 0.690 vs 0.662; 0.708 vs 0.667 | both |

## What this means

- **The capped-loss razor (proposal (a)) is refuted.**
  - A margin-capped loss puts more weight on irrelevant inputs, not less, and generalises worse with 300 noise features. This holds at depth 1 and diagonal depth 2, with and without weight decay.
  - CE's unbounded push on the margin is what strengthens the razor here.
  - The proposal's reasoning, that capping keeps weights where the slack region is narrow, ignored scale invariance. Only slack relative to margin matters, and CE keeps increasing the margin.
- **Inherited initialisation is not the whole story either.**
  - Under CE without weight decay the share falls only by 0.004 over 7000 steps.
  - With the initialisation decayed away (λ = 10⁻²), hinge is still 0.056 higher (depth 1) and 0.165 higher (diag 2).
  - The difference between the losses is a property of the loss, not of the initialisation.
- **Weight decay is the large effect.** With λ = 10⁻² the noise share drops from 0.82–0.88 to 0.13–0.66, and test accuracy at u = 300 rises from 0.66–0.71 to 0.89–0.93. Diagonal depth 2 with CE and weight decay is best: share 0.133, accuracy 0.927.
  - This is Theorem 18's depth effect once a prior (weight decay ≈ Gaussian prior on the factors) is actually present.
  - It also answers Spike 342's caveat: the depth effect there was partly inherited initialisation, while here, with the initialisation forgotten, it is large.
- **For Anselmi's RDZ loss (2611.38168).** If its scale cap acts like hinge's, it should *weaken* the razor against irrelevant inputs relative to CE. This is a prediction about RDZ, not tested here.

