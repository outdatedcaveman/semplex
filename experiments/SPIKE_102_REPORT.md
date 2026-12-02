# Spike 102: Does symmetry entropy at positive temperature switch off hidden units and pull nets toward the minimum circuit?

**Date:** 2026-12-02 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 101 (the circuit majority predicts nets, also on real data) and Spike 47 (the hidden layer does not collapse onto a minimum circuit's cells). **Gaps:** A9 (what the hidden layer represents: does the number of effective hyperplanes fall toward the minimum?) and A3 (mechanism of the Occam pull). **Source:** Portilheiro, Liebana, Saxe & Orbanz, *Renormalized Entropy from Symmetries: Simplicity Bias and Neural Heat Death*, arXiv:2611.27889 (read via Mouseion, abstract and claims).

## The idea from the source

Parameter symmetries (here the positive rescaling of each ReLU unit, and unit permutations) make some functions occupy more parameter volume than others. Under Langevin dynamics with vanishing Gaussian regularisation, the equilibrium distribution over *functions* carries an entropy term. For homogeneous activations this term favours **inactive neurons**. At high temperature, mass concentrates on networks with vanishing output ("heat death").

Our theory says trained nets are pulled toward the **minimum-cost circuit**, which is the circuit with the fewest active hidden units. If that pull is entropic, it should **strengthen with temperature** until heat death. That would give a derivation route for A3: the Occam pull as symmetry entropy. It would also give a positive answer for A9: the effective unit count falls toward the minimum.

## Design

- **Tasks.** The first 100 tasks of `spike36.tasks(6)`: two-hidden-unit threshold targets, n = 6, 48 of 64 inputs seen. Their minimum circuits are in `spike36_raw/occam_n6.json` (cost 3, i.e. 2 hidden units, for 281 of 300 tasks; cost 1 otherwise). The Occam completion is the majority of its 5 sampled circuits; Spike 36's tie convention is replaced by "tie → kernel".
- **Nets.** Two-layer ReLU, width 8, the Spike 36 initialisation.
  - Full-batch gradient descent on the mean logistic loss over seen inputs.
  - Gaussian regularisation wd = 1e-3 on all parameters, step η = 0.05, 8,000 steps.
  - Langevin noise √(2ηT)·ξ added to every parameter at every step.
  - 5 seeds per task; seed 10,200.
- **Temperatures.** T ∈ {0, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2}, the same initial weights and noise seeds at each T.
- **Measures, per temperature.**
  - `fit`: share of nets classifying all seen inputs correctly.
  - `active`: for each unit j, a_j = |w2_j| · ‖(w1_j, b1_j)‖. A unit is active if a_j ≥ 0.1 · max_j a_j and it is non-zero on at least one input. The measure is the median count over fitted nets.
  - `agree_occam` and `agree_kernel`: agreement on held-out inputs over fitted nets, with the kernel `spike36.ntk(6, "relu")`.
  - `collapsed`: share of all nets whose output is constant over the 64 inputs.
- **T\*** is the largest temperature at which fit ≥ 0.90.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H102.1 | Symmetry entropy switches units off | median `active`(T\*) ≤ median `active`(0) − 1 | median `active`(T\*) ≥ median `active`(0) |
| H102.2 | The Occam pull strengthens with temperature | `agree_occam`(T\*) − `agree_occam`(0) ≥ +0.03 | ≤ 0 |
| H102.3 | Heat death exists in the range | `collapsed` ≥ 0.5 at some T in the grid | `collapsed` < 0.1 at every T |

Anything else is *neither*. **Guard:** no verdict on H102.1 or H102.2 if T\* = 0 (no positive temperature fits). Exploratory: whether median `active`(T\*) reaches the minimum hidden width (2).

**Pre-stated reading.**
- **H102.1 and H102.2 held:** the Occam pull has an entropic component predicted by parameter symmetries. A3 gets a candidate mechanism, and A9 a positive answer: the effective unit count falls toward the minimum with noise.
- **H102.1 held, H102.2 broken:** units switch off, but not toward the minimum circuit's function. The entropic simplicity is a different simplicity from circuit cost.
- **H102.1 broken:** the symmetry-entropy mechanism does not act at these temperatures in this setting.

## Commands

```
python -m experiments.spike102 run
python -m experiments.spike102 analyse
```

## Results

`experiments/results/spike102.json`; raw outputs in `spike102_raw/`. 100 tasks × 5 seeds at each temperature.

| T | fit | active units, median (mean) | agree Occam | agree kernel | collapsed |
|---|---|---|---|---|---|
| 0 | 1.000 | 6 (6.30) | 0.889 | 0.823 | 0.00 |
| 1e-06 | 1.000 | 6 (6.30) | 0.888 | 0.824 | 0.00 |
| 1e-05 | 1.000 | 6 (6.29) | 0.888 | 0.823 | 0.00 |
| 0.0001 | 1.000 | 6 (6.33) | 0.885 | 0.825 | 0.00 |
| 0.001 | 1.000 | 7 (6.58) | 0.867 | 0.823 | 0.00 |
| 0.01 | 0.724 | 7 (6.70) | 0.831 | 0.795 | 0.00 |

T\* = 1e-3, the largest temperature with fit ≥ 0.90.

### Verdicts

- **H102.1 BROKEN.** The median active count rises from 6 at T = 0 to 7 at T\*, where the hypothesis predicted at least one fewer unit. Noise switches units *on*, not off.
- **H102.2 BROKEN.** Occam agreement falls from 0.890 to 0.866 at T\*, and to 0.831 at 1e-2. Agreement with the kernel barely moves (0.823 → 0.823).
- **H102.3 BROKEN.** No net collapses to a constant output at any temperature in the grid. Fit is lost (0.72 at 1e-2) before any heat death.

### What this means

- In this finite-time training regime (8,000 steps, wd = 1e-3), the symmetry-entropy simplicity bias of Portilheiro et al. does **not** appear. Langevin noise spreads weight over more units and moves the function away from the minimum circuit.
- So the Occam pull measured here and in Spikes 36–50 is not an equilibrium-entropy effect of noise; it arises at zero temperature.
- That leaves A3's mechanism with the dynamical candidates (feature-learning rate, Spike 43's kernel-then-Occam timing) rather than the thermodynamic one.
- **Limitations.**
  - The source's result is an equilibrium statement as wd → 0 and t → ∞. 8,000 steps at η = 0.05 may not mix at small T, so the test is of the *training* regime, not the equilibrium.
  - The temperature grid ends where fit fails. A heat-death regime may exist beyond 1e-2, but nets there no longer fit their data.
- **A9:** fitted width-8 ReLU nets keep a median of 6 effective units against a minimum of 2, at every temperature. The effective hyperplane count does not fall toward the minimum with noise.
