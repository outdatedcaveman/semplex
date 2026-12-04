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

*(Pre-registered: nothing has been run.)*
