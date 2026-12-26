# Spike 206: Do dead ReLU units explain the flow law's ReLU bias?

**Date:** 2026-12-09 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 203 (P335: the flow law's residual over-prediction is ReLU-specific, +0.021 vs −0.002 for tanh, and is not its horizon, step size or readout). **Gaps:** A3 (residual).

## Why this test

ReLU nets trained with AdamW can lose units for good: a unit inactive on every input gets no gradient. Adam's bias-corrected early steps are large, which makes this likelier than under the flow's fixed-length normalised steps. Dead units shrink the effective width that does the circuit's work. A net with fewer live units should sit nearer the kernel and so be less Occam than the flow predicts, which is the direction of the bias.

## Design

- **Cells.** Spike 185's four ReLU cells (n = 5, 6 × width 16, 32; tasks 100–199).
- **Nets.** Retrained with Spike 185's recipe and seeds, keeping the final first-layer weights.
- **Flow.** Spike 185's flow with its seeds, keeping final weights.
- **Dead unit.** A ReLU unit with pre-activation ≤ 0 on every one of the 2ⁿ inputs.
- **Per task.** The dead fraction (nets: mean over 10 seeds; flow: mean over 5 runs) and the flow's per-task bias (predicted − actual Occam-sides fraction, against Spike 185's measured nets).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H206.1 | Nets have more dead units than the flow | mean over cells of (net dead − flow dead) ≥ 0.05 | ≤ 0 |
| H206.2 | The dead-unit gap tracks the bias, task by task | Spearman ρ(dead gap, per-task bias) ≥ 0.3 | ≤ 0 |

Anything else is *neither*.

**Reading.** Both held: the ReLU bias is dying units, which the flow does not model. The next step is a flow with Adam-like early step sizes (a prospective test). H206.1 broken: the cause lies elsewhere (e.g. momentum).

## Commands

```
python -m experiments.spike206 run
python -m experiments.spike206 analyse
```
