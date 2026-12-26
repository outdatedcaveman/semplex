# Spike 243: Subliminal completion: does a pretrained mechanism bias held-out completions? (law + mechanism reuse)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Nief et al. (Dec 2026): subliminal learning through mechanism reuse.
- Spike 229 (P358): a generic inherited prior does not help.
- `research/MARGIN_FLOW_THEORY.md`: completions sample the cheapest description in the learner's current dictionary.

**Prediction.** If a net already holds a mechanism for function A, then fitting it to new data B makes reusing A's mechanism cheap. Held-out completions should drift towards A's labels even when A and B conflict on the seen data. The drift should vanish when the mechanism is removed.

## Design

- **Tasks.** The first 100 of Spike 139's n = 4 tasks (f_B, 12 seen cells, 4 held cells); 10 seeds each.
- **Donor function A.** For each task (numpy seed 24_300):
  - a random candidate completion g_A, drawn uniformly from its 16;
  - A takes g_A's labels on the held cells and f_B's labels on the seen cells, with 2 random seen cells flipped.
  - So A conflicts with B on 2 seen cells and carries an arbitrary held-out pattern.
- **Net and loss.** Width 32 tanh, raw output, logistic loss, GD lr 0.3 (Spike 224's parameterisation, without centring).
- **Arms** (each nets' init seed 24_301):
  - **FRESH:** 4,000 steps on B's seen cells from random init.
  - **REUSE:** 4,000 steps on all 16 cells of A, then 4,000 steps on B's seen cells.
  - **CONTROL:** as REUSE, but after pretraining the first layer (W1, b1) is redrawn from the init distribution before fitting B. This removes A's hidden mechanism; W2 and b2 are kept.
- **Measure.** Over fitted runs, agreement with g_A on the 4 held cells. Chance is the FRESH arm's agreement with the same g_A, about 0.5.
- **Law.** Over the 16 candidates, exp(−β₁·PN(g) − β₂·Ham(g, g_A)), fitted held out (even/odd tasks, ridge λ = 1 on z-scored features, Spike 232's fitter) on the REUSE completions.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H243.1 | A pretrained mechanism biases held-out completions | agree(REUSE) − agree(FRESH) ≥ 0.10 | ≤ 0.02 |
| H243.2 | The bias needs the hidden mechanism | agree(CONTROL) − agree(FRESH) ≤ 0.03, and agree(REUSE) − agree(CONTROL) ≥ 0.07 | agree(CONTROL) − agree(FRESH) ≥ agree(REUSE) − agree(FRESH) |
| H243.3 | The law with a reuse term describes it | On REUSE completions, ll(PN + Ham) − ll(PN) ≥ 0.10 nats/run | < 0.03 |

Anything between the bounds is NEITHER.

**Guard:** if fewer than 50% of runs fit in any arm, every verdict is NO VERDICT.
