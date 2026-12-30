# Spike 349: a margin-capped loss as a razor knob, or inherited initialisation?

**Date:** 2026-12-30 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 342 (P524; its caveat that, without weight decay, gradient descent keeps the initialisation outside the data span) and the 2026-12-30 reference round (Anselmi, arXiv:2611.38168, the RDZ scale-capped loss); proposal (a) in `research/RAZOR_LAW.md`.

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

(to be filled after the run)
