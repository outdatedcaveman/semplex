# Spike 105: Do GRU units align, axis by axis, with automaton structure?

**Date:** 2026-12-03 · **Status:** pre-registered (this commit, before any analysis of unit axes) · **Follows:** Spikes 87 and 100 (P224: Gram alignment cannot separate W_c + W_o from the state identity). **Gap:** A12. **Source:** de Varda et al., arXiv:2611.26920.

## Why

The state identity P⊥ has no preferred directions, so it predicts no axis alignment with any particular state function. Eigenvectors of W_c + W_o are directional. An axis-sensitive score can therefore separate them where Gram cosine could not.

## Design

- **Data.** Spike 87's saved state centroids: 64 GRU units × m states, for 16 automata (with stay letter) × 2 readouts (linear, MLP) × 3 seeds. They were collected 2026-11-20 and never analysed by axis.
  - Untrained controls: the same GRU, built with the same seed, without training.
  - Only runs with fit ≥ 0.99 count.
- **Target families** (functions on states, π-weighted):
  - state indicators;
  - the top 3 eigenvectors of W_c + W_o (`master_operators`, no heat), and of W_o;
  - the output o.
- **Score.** For each target, the max over the 64 units of the |π-weighted correlation|, averaged within the family.
  - `privilege` = native − mean over 50 Haar rotations of the 64-dim centred unit basis.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H105.1 | GRU units are privileged for states | median privilege(state) ≥ 0.05 | ≤ 0 |
| H105.2 | GRU units are privileged for the W_c + W_o directions | median privilege(eig W_c+W_o) ≥ 0.05 | ≤ 0 |
| H105.3 | They favour W_c + W_o over W_o | median [privilege(eig W_c+W_o) − privilege(eig W_o)] ≥ 0.02 | ≤ 0 |
| H105.4 | State privilege is learned | median [trained − init] privilege(state) ≥ 0.03 | ≤ 0 |

Anything else is *neither*.

## Results

`experiments/results/spike105.json`: 63 fitted runs, 14 automata.

| median privilege (native − rotated) | state indicators | eig W_c+W_o | eig W_o | output o |
|---|---|---|---|---|
| trained | +0.003 | −0.018 | −0.017 | +0.009 |
| untrained | −0.018 | −0.013 | −0.013 | −0.004 |

By readout: the MLP readout gives state +0.017, the linear readout −0.001.

**Verdicts.**
- H105.1 NEITHER.
- H105.2 BROKEN.
- H105.3 NEITHER: W_c+W_o − W_o = +0.004.
- H105.4 HELD: state privilege rises by +0.033 with training.

**Reading.**
- GRU hidden units are not axis-aligned with the W_c + W_o directions. They are slightly *less* aligned than a random rotation of the same geometry, so the axis test gives no support for the two-sided Gramian.
- Training does move units toward individual states (localist tuning), most with an MLP readout, but only to about the chance level of a rotation.
- In 64-unit GRUs on automata with 5–12 states, the code is essentially rotation-free: a population code, unlike the partially canonical first layer of Spike 103.
