# Spike 331: is ReLU's retention of inert weight on parity-gap tasks explained by gating?

**Date:** 2026-12-28 · **Status:** answered (BROKEN, HELD) · **Follows:** Spike 330 (P512).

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

Run 2026-12-28 (`experiments/results/spike331.json`, raw `spike331_runs.json`), 2,269 live units.

| ID | Verdict | Measured |
|---|---|---|
| H331.1 | **BROKEN** | Spearman(unit inert ratio, inactivity) = −0.004 |
| H331.2 | **HELD** (barely) | highest-ratio unit's inactivity A / N = 0.531 / 0.479 = 1.109 (bar 1.10) |

**Reading.**
- Gating does not explain which ReLU units keep inert weight: across units there is no relation at all.
- On parity-gap tasks, the unit carrying the most inert weight is somewhat more often inactive, but only just at the bar.
- The ReLU mechanism behind the 7.1× retention remains unidentified. Cancellation (Spike 330) and unit-level gating (here) both fail as general explanations.
- The remaining candidates are structural: dead-on-the-slice units (inactive exactly on the parity-gap slice), or the order in which units are recruited.
