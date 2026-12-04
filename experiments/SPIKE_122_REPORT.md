# Spike 122: The dynamics of the Occam pull. Do units lock onto the circuit's hyperplanes first, in a predictable order?

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spike 103 (P227: units are partially canonical for the circuit);
- Spikes 102, 106, 107 (the pull is not noise, not the initial kernel, not the Fisher razor);
- Spike 43 (kernel first, Occam from step ~30).

**Gap:** A3 (mechanism; E2 Explains). **Prior art read:**
- Zhang, Saxe & Latham, arXiv:2512.20607 (saddle-to-saddle dynamics explain a simplicity bias);
- Abbe, Boix-Adserà & Misiakiewicz, arXiv:2302.11055 (leap complexity, saddle-to-saddle);
- Kunin et al., *Alternating Gradient Flows*, arXiv:2506.06489 (features learned one at a time, in order of utility).

This spike asks whether those dynamics produce the minimum circuit on the atlas, and whether the order is predictable.

## Design

- **Tasks and circuits.** Spike 103's 100 cost-3 tasks (n = 6) and their up-to-5 sampled minimum circuits (two hidden threshold units each).
- **Training.** The Spike 36 recipe (tanh, width 8, AdamW, 3,000 steps), 10 seeds, seed 12,200. Hidden activations and outputs are recorded at steps 0, 3, 10, 30, 60, 100, 200, 300, 600, 1,000, 2,000 and 3,000. Fitted nets only.
- **Per net, against its best-matching circuit at step 3,000.**
  - `lock_k(t)`: the max over the 8 units of |corr| with circuit unit k's profile (all 64 inputs).
  - `pull(t)`: held-out agreement with the circuit majority minus agreement with the NTK prediction.
  - **Lock time** t_L: the first checkpoint where the mean lock has gained 90% of its total gain.
  - **Pull time** t_O: the first checkpoint where the pull has reached 50% of its final value.
  - **Unit lock times:** the same 90% rule, per circuit unit.
  - **Greedy prediction of the first unit:** the circuit unit with the larger |corr| with the labels on the seen inputs (utility at initialisation, after AGF).

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H122.1 | Units lock onto the circuit before the function follows | t_L ≤ t_O in ≥ 70% of nets where both are defined | ≤ 50% |
| H122.2 | Locking is staged and greedy | among nets whose two unit lock times differ: the later is ≥ 2× the earlier in ≥ 60%, **and** the first-locking unit is the higher-label-correlation one in ≥ 65% | prediction correct ≤ 50% |
| H122.3 | Locking explains the outcome | within-task rank correlation between final mean lock and final Occam agreement ≥ 0.30 | ≤ 0 |

Anything else is *neither*.

**Pre-stated reading.**
- **All held:** a dynamical account of the pull. Training finds the circuit's hyperplanes one at a time, in order of their label utility, and the function then follows. This is the AGF / saddle-to-saddle picture instantiated on minimum circuits, and the first step toward a derivation of the Occam pull.
- **H122.1 broken:** the function moves before the units align. The pull is then a readout-level effect, not unit discovery.

## Results

`experiments/results/spike122.json`: 1,000 nets (100 tasks × 10 seeds), all fitted.

**Mean trajectories** (checkpoints [0, 3, 10, 30, 60, 100, 200, 300, 600, 1000, 2000, 3000]):
- Mean lock: [0.49, 0.499, 0.558, 0.662, 0.712, 0.735, 0.75, 0.756, 0.763, 0.769, 0.779, 0.784]
- Pull (agree with the circuit − agree with the kernel): [-0.0018, -0.0032, -0.0091, -0.0005, 0.0352, 0.058, 0.0711, 0.0781, 0.0887, 0.0925, 0.0986, 0.1019]

### Verdicts

- **H122.1 BROKEN.** Units reached 90% of their lock gain before the pull reached half its final value in only 19% of the 679 nets where both are defined.
  - Exploratory, with the same 50% threshold for both: units lead in 25%, tie in 14%, and the pull leads in 61%.
- **H122.2 NEITHER.**
  - Locking is strongly **staged**: one circuit unit locks at least twice as early as the other in 88% of nets.
  - The greedy (label-utility) prediction of which unit locks first is right in 62%, against a 65% bar.
- **H122.3 NEITHER.** Within-task rank correlation of final lock with final Occam agreement is 0.18.

### Reading

- **The function moves to the circuit before the units do.** The pull appears between steps 30 and 100, while the units are still sharpening; their lock keeps creeping up to step 3,000.
  - So the Occam pull is **not** driven by units first discovering the circuit's hyperplanes, after which the function follows. It is a function-level move during the transition out of the kernel phase, and the units align afterwards.
  - This also explains why final lock predicts Occam agreement only weakly (0.18).
- **Within the units, discovery is staged:** one hyperplane at a time, as the saddle-to-saddle and AGF accounts predict (88% of nets).
  - The order follows label utility only modestly (62%), so utility at initialisation is not the whole ordering rule.
- **For the mechanism (A3):** derive the pull at the level of the function, i.e. which completion the post-kernel dynamics selects. Unit discovery comes later.
