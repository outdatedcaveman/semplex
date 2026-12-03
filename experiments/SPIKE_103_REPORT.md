# Spike 103: Are trained hidden units matched to minimum-circuit units beyond a rotation?

**Date:** 2026-12-03 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 47 (the layer does not collapse onto a minimum circuit's cells) and Spike 102. **Gap:** A9. **Source:** de Varda et al., *Partially canonical axes in LLM representations*, arXiv:2611.26920.

## Why

Our earlier tests of the hidden layer were rotation-invariant (cells, Grams), so they could not see whether individual units carry the circuit's hyperplanes. The source's method is axis-sensitive:
- match each target unit to its best-correlated source unit;
- compare the native basis with a random rotation of it (chance level) and with the best linear readout (ceiling).

## Design

- **Tasks.** The first 100 Spike 36 tasks whose minimum circuit has cost 3 (two hidden threshold units); n = 6, 48 of 64 inputs seen.
- **Minimum circuits.** Up to 5 per task, sampled with `netsolve.solve(rand_obj = 0…4)` at |w| ≤ 4 and verified on the seen inputs. Each hidden unit's profile is its step output on all 64 inputs.
- **Nets.** The Spike 36 recipe (tanh, width 8, AdamW lr 0.03, wd 0.03, 3,000 steps), 10 seeds per task, seed 10,300. Only fitted nets count. Profiles are the tanh activations on all 64 inputs, both trained and at initialisation.
- **Scores** (for each net, the best of its task's circuits):
  - `native`: mean over the circuit's 2 units of the max over the 8 net units of |correlation|.
  - `rot`: the same after a Haar rotation of the centred 8-dim activations, averaged over 20 draws.
  - `ceil`: mean multiple correlation of each circuit unit on all 8 units.
  - `privilege` = native − rot.
  - Mismatch control: the same scores against the circuits of the next task.

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H103.1 | Trained units are privileged for the minimum circuit's units | median privilege ≥ 0.05 | ≤ 0 |
| H103.2 | The privilege is specific to the task's own circuit | median (privilege − mismatched privilege) ≥ 0.03 | ≤ 0 |
| H103.3 | The privilege is learned | median (privilege − privilege at init) ≥ 0.03 | ≤ 0 |
| H103.4 | Units are partially, not fully, canonical | median (ceil − native) ≥ 0.05 | ≤ 0.02 (fully canonical) |

Anything else is *neither*.

## Results

*(Pre-registered: nothing has been run.)*
