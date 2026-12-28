# Spike 331: is ReLU's retention of inert weight on parity-gap tasks explained by gating?

**Date:** 2026-12-28 · **Status:** pre-registered (no counted run yet) · **Follows:** Spike 330 (P512).

## Question

ReLU networks keep 7.1× more inert weight on parity-gap tasks, without cross-unit cancellation (Spike 330). The threshold model offers a second channel besides cancellation: **masked flips**, where a unit's inert shift is harmless on rows where it does not matter (P498). The ReLU analogue is **gating**. A unit that is inactive (z ≤ 0) on many rows receives no gradient from those rows, so inert weight it carries there is never pushed down.

## Setup

- **Networks.** The same ReLU networks as Spike 330, re-trained with the same seeds (deterministic).
- **Per live unit:** inert-to-relevant ratio, and the inactivity fraction (share of the 64 rows with pre-activation ≤ 0).
- **Script.** `python -m experiments.spike331 run` / `analyse` → `experiments/results/spike331.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H331.1 | Gated units keep inert weight | Spearman(unit inert ratio, inactivity) ≥ 0.2 over all live units | ≤ 0 |
| H331.2 | Parity-gap tasks put their inert weight on more-gated units | median over tasks of the inactivity of each run's highest-ratio unit, A / N ≥ 1.10 | ≤ 1.00 |

Otherwise NEITHER.

## Results

(none yet)
