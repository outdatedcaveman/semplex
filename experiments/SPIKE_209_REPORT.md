# Spike 209: Is the flow law's ReLU bias the readout's regularisation?

**Date:** 2026-12-09 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 203, 206 and 207 (P335–P337: the ReLU residual, +0.021, is not horizon, step size, refit frequency, dead units, momentum or weight decay on the first layer). **Gaps:** A3 (residual).

## Why this test

Spike 185's nets are trained full-batch, so sampling noise cannot be the missing piece. The remaining difference is the readout:
- the flow refits it as logistic regression with ridge λ = 10⁻³;
- the nets train it jointly under AdamW weight decay 0.03.

A more regularised readout spreads weight over more units, which could make nets less Occam, as observed, and more so for ReLU, whose units have unbounded activations.

## Design

Spike 185's 8 cells and flow seeds, with the flow's readout ridge λ ∈ {10⁻³ (base), 10⁻², 3·10⁻², 10⁻¹}. Bias by activation and task-level r, as in Spike 207.

## Hypothesis and kill criterion

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H209.1 | Readout regularisation accounts for the ReLU bias | some λ halves \|mean ReLU bias\| relative to base, with \|tanh bias\| ≤ 0.01 and r ≥ 0.9 | no λ does |

A held λ is a fitted correction and needs a prospective test on fresh cells.

## Commands

```
python -m experiments.spike209 run
python -m experiments.spike209 analyse
```
