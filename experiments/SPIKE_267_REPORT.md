# Spike 267: Alignment on 16-bit strings where locality matters (follows Spike 265)

**Date:** 2026-12-16 · **Status:** pre-registered (this commit, before any task generation or training) · **Follows:**
- Spike 264 (P392): the alignment principle in a reanalysis.
- Spike 265: at n = 4, sensitivity-optimal truths are almost always path-norm-optimal too, so the LOCAL family is nearly empty.

**Theory:** a transformer shares weights across positions, so translation-invariant local pattern detection is cheap for it and expensive for an MLP, which needs separate units per position. A small threshold circuit over a few distant bits is cheap in path norm but neither local nor translation-invariant.

## Design

- **Inputs:** 16-bit strings.
- **Tasks:** 20 per family (numpy seed 26_700); positive rate between 25% and 75% over all 65,536 strings, otherwise redrawn.
  - **LOCAL:** f(x) = [count of occurrences of a random pattern p in x ≥ k], with |p| ∈ {2, 3} and k ∈ {1, 2}. Translation-invariant and local.
  - **CIRCUIT:** f(x) = [w·x_S + b ≥ 0] or an AND/OR of two such thresholds, over random position sets S of size 3, with integer weights in {−2, …, 2}\{0}. Non-local and not translation-invariant.
- **Data per task:** 200 training strings and 1,000 disjoint test strings, uniform (numpy seed 26_701).
- **Learners, 3 seeds per task:**
  - MLP: ±1 inputs, width 64, tanh, logistic, Adam 10⁻², 2,000 steps (numpy seed 26_702).
  - Transformer: Spike 228's architecture on 16 bit tokens with learned positions (d 32, 2 layers, single head, FF 64 tanh, pre-norm, mean pool), Adam 3·10⁻³, 1,500 steps (torch seed 26_703).
- **Measure:** test accuracy averaged over runs that fit the training set (training accuracy ≥ 0.99).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H267.1 | Alignment interaction | [acc_TF − acc_MLP](LOCAL) − [acc_TF − acc_MLP](CIRCUIT) ≥ 0.10 | ≤ 0 |
| H267.2 | Each architecture wins its own family | acc_TF − acc_MLP ≥ 0.03 on LOCAL **and** acc_MLP − acc_TF ≥ 0.03 on CIRCUIT | Either sign is reversed |

Anything between the bounds is NEITHER.

**Guard:** if either architecture fits fewer than 80% of runs, both verdicts are NO VERDICT.

## Results (2026-12-16)

| | LOCAL (pattern count ≥ k) | CIRCUIT (3-position thresholds) |
|---|---|---|
| MLP (tanh, width 64) | 0.739 | 0.961 |
| Transformer (16 tokens) | 0.728 | **0.989** |

Fit 1.0 for both learners. d_local = −0.011, d_circuit = +0.029, interaction **−0.040**.

- **H267.1 BROKEN:** the interaction is −0.040 (held needed ≥ 0.10; broken ≤ 0).
- **H267.2 BROKEN:** both signs are reversed. The transformer is slightly worse on LOCAL and better on CIRCUIT.

**Reading.** The families were labelled by intuition ("locality" vs "circuit"), not by the two energies as in Spike 265. A 3-position threshold is a 3-junta. It is cheap under *both* energies: low sensitivity and low degree for the transformer, a small path norm for the MLP. The transformer, whose energy also favours few relevant coordinates, wins it. The counting tasks are global sums over windows. They are translation-invariant but have high total influence, so neither learner extrapolates them from 200 strings. The failure says the alignment principle must be applied with each family defined by the learner energies themselves (Spike 265, P405). The surface notion of "locality" is not a proxy for transformer energy.
