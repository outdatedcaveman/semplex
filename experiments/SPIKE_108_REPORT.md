# Spike 108: Plato's Key on the atlas. Does a rotated hidden "key" carry the donor's answer, and is that answer the circuit's?

**Date:** 2026-12-03 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 103 (the first layer is partially canonical for the minimum circuit) and P225 (seeds split where circuits split). **Gaps:** A11 (shared geometry up to a gauge), A9, A4. **Source:** Hazy Research, *Plato's Key* (2026-11-25), as summarised in `charter/LITERATURE_REVIEW.md`.
- In the source, swapping a donor LLM's subject-token key, rotated by centred orthogonal Procrustes with one global scale, transfers the donor's answer.
- Results: median 41% (73% of self-swap); controls ≤ 2.2%; ridge rarely better; chains keep 99%; 18% of "dark memories" are recovered.

## The adaptation

A two-layer net is a key–value store: the hidden layer is the key, the readout the value. For one task:
- donor net A and recipient net B are trained on the same seen inputs;
- the map from A's hidden activations to B's is fitted on the 48 **seen** inputs (both nets fit them, the analogue of "facts both models recall");
- on the 16 **held-out** inputs, A's rotated key is fed to B's readout.

**Transfer** = B now outputs A's answer. The informative inputs are the held-out inputs where A and B *disagree*: there B produces an answer it did not produce on its own (the analogue of dark memories).

## Design

- **Tasks.** The first 150 cost-3 Spike 36 tasks (n = 6).
- **Nets.** The Spike 36 recipe for tanh width 8, and the same with ReLU width 32 (learning rate and output scale × √(8/32)). 4 seeds each; seeds 10,800 and 10,801. Only fitted nets.
- **Pairs per task.**
  - tanh8 → tanh8 (two seeds);
  - relu32 → relu32;
  - tanh8 → relu32 and relu32 → tanh8 (semi-orthogonal maps);
  - a chain tanh8 → relu32 → tanh8′ against the direct tanh8 → tanh8′.
- **Maps.**
  - `rot`: centred Procrustes plus a global norm-ratio scale.
  - Controls: `random` (a random semi-orthogonal map, same scale) and `shuffled` (Procrustes fitted on permuted pairs).
  - Ceiling: `ridge` (λ = 1e-2).
- **Circuit link.** At each disagreement input, the donor's answer is labelled Occam if it equals the minimum-circuit majority (Spike 36's 5 circuits; ties go to the kernel).

## Hypotheses

Transfer rates are pooled over disagreement inputs.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H108.1 | A rotation transfers the donor's answer (tanh8 → tanh8) | rot ≥ 0.30 and rot − max(random, shuffled) ≥ 0.20 | rot − control ≤ 0.05 |
| H108.2 | A rotation is nearly enough | max over pair types of (ridge − rot) ≤ 0.05 | ≥ 0.15 |
| H108.3 | It works across architecture and width | min(tanh8→relu32, relu32→tanh8) ≥ 0.25 | ≤ 0.10 |
| H108.4 | Chains compose | chain / direct ≥ 0.90 | ≤ 0.70 |
| H108.5 | Circuit answers transfer more easily | median over pair types of [transfer when the donor's answer is Occam − when it is not] ≥ 0.10 | ≤ 0 |

Anything else is *neither*.

## Results

`experiments/results/spike108.json`: 150 tasks, all nets fitted. Transfer is pooled over held-out inputs where donor and recipient disagree ("dis"), and over all held-out inputs ("all").

| pair | dis. points | rot | ridge | random | shuffled | all: rot | all: random | rot, donor answer = Occam | rot, donor answer ≠ Occam |
|---|---|---|---|---|---|---|---|---|---|
| tanh8->tanh8 | 208 | 0.712 | 0.745 | 0.495 | 0.558 | 0.950 | 0.557 | 0.743 | 0.682 |
| relu32->relu32 | 168 | 0.649 | 0.482 | 0.506 | 0.470 | 0.938 | 0.596 | 0.733 | 0.551 |
| tanh8->relu32 | 263 | 0.745 | 0.719 | 0.517 | 0.536 | 0.937 | 0.596 | 0.798 | 0.694 |
| relu32->tanh8 | 263 | 0.730 | 0.631 | 0.551 | 0.513 | 0.930 | 0.591 | 0.858 | 0.597 |

Chain tanh8 → relu32 → tanh8′: 0.721 on disagreement inputs, against 0.712 direct (ratio 1.01).

### Verdicts

- **H108.1 NEITHER.** Rotation transfers the donor's answer on 71% of disagreement inputs against 50–56% for the controls. The margin (+0.15) is short of the +0.20 bar.
  - Note: with binary answers, the control floor is about 0.5, not about 0 as in the source.
  - On all held-out inputs, rotation 0.95 against random 0.56.
- **H108.2 HELD.** Ridge never beats rotation by more than 0.034. Ridge does worse in 3 of 4 pair types (it overfits the 48 points).
- **H108.3 HELD.** Across architecture and width (tanh8 ↔ relu32): 0.73–0.75.
- **H108.4 HELD.** Chains keep 101% of direct transfer.
- **H108.5 HELD.** Answers that agree with the minimum circuit transfer more easily: median asymmetry +0.143 over pair types (+0.06, +0.18, +0.10, +0.26).

### Reading

- **Plato's Key reproduces on the atlas, across seeds, activations and widths.** Two nets trained on the same seen inputs hold their hidden codes in the same geometry up to one rotation and one scale.
  - A donor's held-out answer can be written into a recipient by rotating the key.
  - Rotation is as good as or better than a general linear map, and maps compose without loss.
- **The shared geometry carries the circuit preferentially.** When the donor's answer is the minimum circuit's, the rotated key transfers it 74–86% of the time; when it is not, 55–69%.
  - So the gauge-invariant content shared across nets is biased toward the minimum circuit. This links the PRH-style universality (A11) to the Occam pull.
  - It fits Spike 103 (partially canonical units) and P225 (seeds split where circuits split).
- **Caveat on H108.5.** The asymmetry may partly reflect recipients being closer to the Occam answer on their own, i.e. a weaker decision margin away from the circuit. A follow-up should control for the recipient's own logit margin at those inputs.
