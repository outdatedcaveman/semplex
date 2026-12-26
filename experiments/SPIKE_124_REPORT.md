# Spike 124: Why does the early first-layer update favour the minimum circuit? One giant step and local Chow structure

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 123 (P247: the pull is early kernel adaptation by the first layer). **Gap:** A3.

## The analytic candidate

At initialisation the gradient on unit j's weights [w_j; b_j] is

W2_j · Σ_{x seen} (p(x) − y(x)) · σ′(w_j·x + b_j) · [x; 1].

With p ≈ ½ at initialisation, its label-driven part is the **local Chow vector**

c_j = sign(W2_j) · Σ_seen (y − ½) · σ′(w_j·x + b_j) · [x; 1].

This is the correlation between the label and the input (the degree-1 Fourier, or Chow, coefficients), *weighted by where unit j is sensitive*. Near a true hyperplane of a two-unit threshold circuit, that local correlation points along the hyperplane's normal. So every unit is tilted toward the nearest circuit hyperplane.

By Chow's theorem, degree-1 coefficients determine a threshold function. This could make the minimum circuit the natural endpoint of the first update. Prior art: Ba et al. 2022 (one gradient step learns a spike aligned with the target); Damian, Lee & Soltanolkotabi 2022 (features from gradient descent); O'Donnell & Servedio (Chow parameters).

## Design

- **Tasks and recipe.** Spike 103's 100 cost-3 tasks (n = 6), 10 seeds, seed 12,400; full training is the Spike 36 recipe.
- **Arms.** All share the same initialisation, and train only the readout (3,000 AdamW steps) on the given features:
  - `giant_ρ`: one plain gradient step on the first layer with ‖Δ‖ = ρ‖W‖, ρ ∈ {0.5, 1, 2, 4}. Pre-registered selection: the ρ with the highest seen-fit rate, ties to the smaller ρ.
  - `two_giant_1.0`: two such steps.
  - `global_chow`: every unit's weights replaced by ±‖w_j‖ times the *global* Chow direction of the seen labels (the same direction for all units, biases kept). This control removes the local, σ′-weighted part.
- **Pull.** Agreement with the circuit majority minus agreement with the NTK on held-out inputs, over *all* nets, whether they fit or not; fit rates are reported. Recovery = pull(arm) / pull(full).
- **Direction test.** Per unit, the cosine between the actual first-layer change over steps 0–30 of full training (AdamW) and the local Chow vector at initialisation.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H124.1 | One giant first-layer step already carries the pull | recovery(selected ρ) ≥ 0.50 | ≤ 0.20 |
| H124.2 | The early update is the local Chow direction | median per-unit cosine ≥ 0.70 | ≤ 0.40 |
| H124.3 | The *local* (σ′-weighted) structure matters | max(one-step, two-step recovery) − recovery(global Chow) ≥ 0.20 | ≤ 0 |

Anything else is *neither*.

## Results

`experiments/results/spike124.json`: 1,000 nets.

| arm | seen-fit rate | agree circuit | pull (all nets) |
|---|---|---|---|
| full | 1.000 | 0.894 | +0.0955 |
| giant_0.5 | 0.191 | 0.794 | -0.0134 |
| giant_1.0 | 0.232 | 0.803 | -0.0097 |
| giant_2.0 | 0.207 | 0.796 | -0.0092 |
| giant_4.0 | 0.134 | 0.784 | -0.0161 |
| two_giant_1.0 | 0.256 | 0.804 | +0.0024 |
| global_chow | 0.000 | 0.809 | -0.0244 |

- Selected ρ = 1.0 (highest seen-fit).
- Recovery: one giant step -0.10, two +0.02, global Chow -0.26.
- Median per-unit cosine between the first-layer change over steps 0–30 and the local Chow vector at initialisation: **0.80**.

### Verdicts

- **H124.1 BROKEN.**
- **H124.2 HELD.**
- **H124.3 HELD, formally:** +0.28. This margin comes from the global-Chow control being *negative*. Both giant-step arms are near zero, so the substantive reading is that neither carries the pull.

### Reading

- **The direction of the early update is the local Chow vector.** Each unit moves toward the label–input correlation weighted by its own sensitivity σ′ (cosine 0.80, despite Adam's coordinate-wise rescaling).
- **One or two large steps in that direction do not produce the pull, or even fitting** (23–26% fit). The early kernel adaptation of P247 is *iterated*: over ~100 steps the residual (y − p) replaces (y − ½), and the units' sensitive regions move.
- So the mechanism is not a one-shot spike (Ba et al.) but a **residual-driven, local-Chow flow**: each unit repeatedly tilts toward the label correlation that is *left unexplained*, inside its own slab. That is boosting-like, and it would also explain the staged unit discovery of P246.
- **Next (Spike 125):** isolate the ingredients, i.e. residual feedback vs a fixed (y − ½) weighting, Adam vs plain gradient descent, and a trained vs frozen readout.
