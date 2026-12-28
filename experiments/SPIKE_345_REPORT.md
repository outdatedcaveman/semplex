# Spike 345: does a coordinate-wise input gate make a trained MLP ignore irrelevant inputs?

**Date:** 2026-12-28 · **Status:** answered (HELD ×3) · **Follows:** Spikes 341, 342 (P523, P524); Propositions 19 and 21 in `research/RAZOR_LAW.md`.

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

## Results

Run 2026-12-28 (`experiments/results/spike345.json`; 18 runs per cell).

| data | model | acc u = 0 | acc u = 300 | noise share u = 300 |
|---|---|---|---|---|
| cancer | dense | 0.947 | 0.912 | 0.779 |
| cancer | dense2 | 0.947 | 0.910 | 0.806 |
| cancer | gate1 | 0.939 | 0.928 | 0.483 |
| cancer | gate2 | 0.940 | 0.941 | 0.159 |
| digits | dense | 0.988 | 0.948 | 0.665 |
| digits | dense2 | 0.988 | 0.943 | 0.699 |
| digits | gate1 | 0.986 | 0.972 | 0.235 |
| digits | gate2 | 0.977 | 0.970 | 0.016 |

| ID | Verdict | Measured |
|---|---|---|
| H345.1 | **HELD** | noise share dense > gate1 > gate2: 0.78 > 0.48 > 0.16 (cancer), 0.67 > 0.24 > 0.016 (digits) |
| H345.2 | **HELD** | gate1 beats dense in 18/18 runs on each dataset; gate2 in 17/18 on each |
| H345.3 | **HELD** | dense2 − dense: accuracy −0.003 and −0.005; share +0.027 and +0.034 |

**Reading.**
- One elementwise input gate in front of an ordinary ReLU MLP, trained by gradient descent with weight decay, makes it largely indifferent to 300 irrelevant inputs.
  - With two gates on breast-cancer, accuracy at u = 300 (0.941) equals the noise-free accuracy (0.940), and only 16% of the first-layer weight sits on noise.
  - On digits, two gates put 1.6% of the weight on noise.
- An extra dense layer changes nothing: the dense null of Proposition 21 holds in trained nonlinear networks.
- At u = 0 the gates cost a little accuracy on digits (0.977 against 0.988 for gate2), which is consistent with a stronger sparsity bias.
- This is the practical face of the razor law: depth lowers the razor exponent only along a privileged basis.
- The optimisation-side explanation (weight decay on a gate and its column acts as a group-ℓ₁ penalty) is known in spirit. What is new is that the prior-volume law predicted the ordering, including the null, in advance.
