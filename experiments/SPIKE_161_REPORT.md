# Spike 161: Repairing the flow where it weakens: co-trained readout, Adam scaling or longer flow?

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 158 (P285: on sparse XOR with 400 samples in 16 dimensions the reduced flow falls to 94.5% of the seed ceiling). **Gap:** A3.

## Why this test

The reduced flow abstracts three things away from real training:
- it refits the readout exactly instead of co-training it;
- it takes norm-preserving, per-unit-normalised steps instead of Adam's per-coordinate ones;
- it runs a fixed 300 steps.

On Spike 158's tasks the abstraction costs 5.5% of the ceiling. Restoring one ingredient at a time shows which one the nets' behaviour depends on in this regime.

## Design

- **Tasks and nets.** Spike 158's 20 sparse-XOR tasks, with the nets retrained by the same deterministic call (`spike154.nets`, seed 15,850 + t), so they are identical.
- **Flow variants** (width 32, 5 seeds, seed 16,100 + t, the Spike 154 initialisation):
  - `base`: Spike 154's flow, unchanged (300 steps, η = 0.05, exact readout every 10 steps).
  - `long`: `base` with 1,000 steps.
  - `cotrain`: units move by the normalised local residual correlation with η = 0.005 for 3,000 steps (the same total path as `base`). The readout starts at N(0, 0.5²) and is co-trained by AdamW (lr 0.03, wd 0.03, the nets' recipe) on the current features, never refit. The residual uses the co-trained readout.
  - `adam`: units are updated by Adam (lr 0.03, β = (0.9, 0.999), no weight decay) on the local residual-correlation direction c_j, 3,000 steps, with exact readout every 100 steps.
- **Measure.** `agree / ceiling` per task, averaged over tasks.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H161.1 | Some single ingredient restores the ceiling | max over {long, cotrain, adam} of mean `agree/ceiling` ≥ 0.98 | all ≤ `base` |
| H161.2 | The co-trained readout is the missing ingredient | `cotrain` ≥ `base` + 0.02 | `cotrain` ≤ `base` |
| H161.3 | Adam's per-coordinate scaling is the missing ingredient | `adam` ≥ `base` + 0.02 | `adam` ≤ `base` |

Anything else is *neither*.

## Commands

```
python -m experiments.spike161 run
python -m experiments.spike161 analyse
```

## Results

(to be filled after the run)
