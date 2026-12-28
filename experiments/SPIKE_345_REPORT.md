# Spike 345: does a coordinate-wise input gate make a trained MLP ignore irrelevant inputs?

**Date:** 2026-12-28 · **Status:** pre-registered · **Follows:** Spikes 341, 342 (P523, P524); Propositions 19 and 21 in `research/RAZOR_LAW.md`.

## Question

The razor law says depth weakens the razor only along a privileged basis (Propositions 19 and 21). In a practical network that becomes an architectural prediction:
- one elementwise input gate s ⊙ x in front of an ordinary ReLU MLP should make it much less sensitive to irrelevant inputs;
- two gates (s₁ ⊙ s₂ ⊙ x) should help more;
- adding a dense hidden layer should not help.

Weight decay is used, so training forgets its initialisation. This removes Spike 342's caveat.

Known optimisation-side context: with L2 weight decay, a gate s_i times a column W_{:,i} acts as a group-ℓ₁ penalty on the effective columns (a Hadamard-product argument in the style of Hoff, arXiv:1611.00040). Two gates give a stronger quasi-norm. The question here is whether the prediction from prior volume shows up in trained networks on real data.

## Design

- Data:
  - breast-cancer: 30 features, 60 training points;
  - digits 3 vs 8: 64 pixels, standardised, 100 training points.
- u ∈ {0, 300} added N(0,1) noise features; 6 splits × 3 initialisations.
- Models: ReLU MLP of width 32 (dense); two hidden layers (dense2); one gate s ⊙ x before the MLP (gate1); two gates (gate2). Gates are initialised at 1.
- Training: logistic loss, full-batch gradient descent with momentum 0.9, learning rate 0.05, 3000 steps, weight decay 10⁻³ on all weights.
- Measured: test accuracy, and the noise share of the squared norms of the effective first-layer columns.
- *Check before registration:* finite-difference gradients agree to within 1.2·10⁻¹⁰ for all four models. One run takes 0.2–0.35 s.

## Hypotheses (u = 300, both datasets)

| ID | Hypothesis | Held if | Broken otherwise |
|---|---|---|---|
| H345.1 | gates move weight off noise inputs | noise share dense > gate1 > gate2 on both datasets | |
| H345.2 | gates generalise better | accuracy gate1 > dense and gate2 > dense on both datasets | |
| H345.3 | dense depth does nothing | \|acc(dense2) − acc(dense)\| ≤ 0.02 and \|share difference\| ≤ 0.05 on both datasets | |
