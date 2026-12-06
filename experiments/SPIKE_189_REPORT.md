# Spike 189: Rosetta units in Boolean nets: sublinear scaling, polarisation and function

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Dravid, Bahri, Efros & Gandelsman (NeurIPS 2026, arXiv 2606.03990; blog of 2026-12-05). They find that units matched across models by mutual nearest neighbours ("Rosetta neurons") grow sublinearly with model size (∝ N^0.5–0.7), become more monosemantic with scale, and matter more under ablation. This spike also builds on our P242/P227 (partial cross-seed canonicity) and P226 (nets keep more effective units than the minimum circuit). **Gaps:** A9, F1.

## Why this test

Our atlas has what their LLM setting lacks: a known small set of features, the minimum circuit's 2–3 hyperplanes.
- **Their superposition model:** the Rosetta count R ∝ N^(1/β). It is sublinear because only the important features earn dedicated units.
- **Our minimum-circuit view:** if what seeds share is the circuit, R should grow much more slowly than width and approach a small number. The units shared across seeds should also be the *decisive* ones, as in their ablation, and more *binary*, i.e. indicator-like (their polarisation; our C13 indicator alignment).

Testing their three claims in a setting where the features are known says whether "Rosetta" means "minimal mechanism".

## Design

- **Tasks.** Spike 36's n = 6 compiled tasks 200–229 (unused so far), with 75% of inputs seen.
- **Nets.** tanh nets at widths m ∈ {8, 16, 32, 64, 128}, AdamW recipe of Spike 177 (3,000 steps, lr 0.03·√(8/m), weight decay 0.03). Two seeds per task, A and B, from one generator (seed 18,900 + m). Only pairs where both fit are used.
- **Rosetta units.** Mutual nearest neighbours between A's and B's hidden units by |Pearson r| of activations over all 64 inputs (k = 1, as in the paper).
- **Binarity.** The mean of |tanh(pre-activation)| over inputs (1 means a perfect indicator).
- **Ablation (width 32).** Zero the output weights of all Rosetta units of A, or of an equal number of random non-Rosetta units. Score the fraction of held-out outputs that flip.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H189.1 | The Rosetta count grows sublinearly with width | the fit R = c·m^α over mean counts has α ≤ 0.8 and R² ≥ 0.9 | α ≥ 1.0 |
| H189.2 | Polarisation: Rosetta units are more indicator-like, increasingly with width | binarity(Rosetta) − binarity(non) ≥ 0.05 at every width, and larger at 128 than at 8 | mean gap ≤ 0 |
| H189.3 | Rosetta units carry the held-out computation | at width 32, flip(Rosetta) − flip(random non-Rosetta) ≥ 0.02 | ≤ 0 |

Anything else is *neither*. α is also reported against the paper's 0.5–0.7.

## Commands

```
python -m experiments.spike189 run
python -m experiments.spike189 analyse
```
