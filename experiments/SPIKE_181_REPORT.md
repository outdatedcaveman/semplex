# Spike 181: Does the extracted automaton generalise further than the network it came from, and can we tell without labels when extraction is right?

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 180 (P307: Nerode refinement recovers the exact automaton from 27 of 32 GRUs from network behaviour alone; geometry-only clustering recovers 9, and oracle-k clustering 0). **Front:** applications (robust ML; mechanistic interpretability). **Gaps:** E3 applications line.

## Why this test

Spike 180 showed that extraction works. Two questions decide whether it is *useful*:

1. **Repair.** RNNs trained at length 30 often drift at much longer lengths: hidden states leave the region seen in training. The extracted machine has no continuous state to drift. If it is exact, it is correct at every length. So extraction is also a way to *distil a network into a version that generalises in length*.
2. **Trust without labels.** In practice the true automaton is unknown, so one needs a label-free signal that the extraction is right. Nerode refinement predicts one. If the network's behaviour is finite-state, the minimised machine should not depend on the fine resolution K. Machines extracted at K = 32, 48 and 64 should then be mutually equivalent. Instability signals the opposite.

## Design

- **Models and extraction.** The same 32 GRUs and the same extraction procedure as Spike 180 (same data seed 18,000 + id, majority rules, Moore minimisation), at K ∈ {32, 48, 64}. The K = 48 machine is the extracted model.
- **Length test.** 300 random strings at each length T ∈ {30, 120, 480} (seed 18,100 + id + T). Score per-position accuracy against the true automaton for the network (sign of its readout) and for the K = 48 machine.
- **Stability flag.** The flag is true if the three machines are pairwise output-equivalent on all nonempty words (product search between the machines; no ground truth used).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H181.1 | The extracted machine generalises in length at least as well as the network | at T = 480: machine ≥ network accuracy in ≥ 28 of 32 models, and mean(machine − network) ≥ 0.02 | mean(machine − network) ≤ 0 |
| H181.2 | K-stability is a label-free certificate of correct extraction | the flag agrees with exactness (K = 48 machine ≡ truth) in ≥ 28 of 32 models, and ≥ 95% of stable models are exact | agreement ≤ 20 of 32 |

Anything else is *neither*.

**Guard.** If the networks are ≥ 0.99 accurate at T = 480 in ≥ 28 models, there is nothing to repair: H181.1 gets NO VERDICT, and the network's length robustness is reported instead.

**Pre-stated reading.**
- **Both held:** a practical pipeline.
  1. Extract by Nerode refinement.
  2. Check stability across K.
  3. If stable, deploy the machine.

  This turns a trained RNN into a verified, length-robust program without access to the ground truth.
- **H181.1 broken:** the networks generalise better than their extractions. The residual non-exact cases then dominate, and extraction is an interpretability tool only.

## Commands

```
python -m experiments.spike181 run
python -m experiments.spike181 analyse
```
