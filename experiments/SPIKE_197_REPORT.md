# Spike 197: Is representational drift in trained GRUs a rigid motion that preserves Nerode geometry?

**Date:** 2026-12-07 · **Status:** pre-registered (this commit, before any run) · **Follows:** Sylte, Kilias, Bartos & Sauer, *Nat Commun* 17, 12243 (2026), "Representational drift in hippocampal CA1 is geometrically preserved". There, place-cell drift is a translation plus rotation in population space that preserves the population geometry, and compensating for it recovers tuning. Also follows our P294–P304 (Nerode geometry with a proved lower bound) and P299–P300 (alignment from geometry, Nerode rigidity). **Fronts:** F3 (a question outside ML: why drift preserves geometry) and A12. **Gaps:** F3, A12.

## Why this test

Our theory says the geometry *between meanings* is constrained by behaviour:
- Nerode-separated states must stay at least 2m/(LΛᵏ) apart (P303), and learners sit near that minimum (P304).
- Individual units, by contrast, are not constrained. Any rotation of the hidden code that the dynamics absorb leaves behaviour intact.

So when weights keep changing under constant behaviour, drift should mostly be a rigid motion of the population code: unit tuning changes, inter-state geometry stays. This is the hippocampal finding, derived here from a learning-theoretic constraint rather than observed.

## Design

- **Models.** Spike 113's 16 trained `gru_a` models.
- **Drift.** 5 "days" × 400 steps of continued training on the same task (Adam, lr 10⁻³, batch 64). After every step, multiplicative-scale weight noise is added: each parameter gets N(0, (0.01·std)²), a stand-in for synaptic turnover. Seed 19,700 + id.
- **Day 0 vs day 5,** on the same 300 test sequences (positions ≥ 5):
  - **Unit tuning drift:** the mean over units of the Pearson correlation between a unit's state-mean tuning on day 0 and day 5.
  - **Geometry:** Spearman correlation between the state-mean distance matrices of day 0 and day 5.
  - **Rigidity:** map the day-5 state means (fitted on the first half of day-5 data) onto day 0 by orthogonal Procrustes (rotation + translation), then by a general linear map. Score R²_rot / R²_lin.
  - **Recovery:** a day-0 state decoder (logistic regression on hidden states), applied to the held-out half of day 5, raw vs Procrustes-aligned.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H197.1 | (manipulation check) units drift | median unit-tuning correlation ≤ 0.5 | > 0.5 |
| H197.2 | Nerode geometry is preserved | geometry ρ ≥ 0.9 in ≥ 75% of automata | median ρ ≤ 0.6 |
| H197.3 | Drift is (near-)rigid | median R²_rot / R²_lin ≥ 0.9 | ≤ 0.7 |
| H197.4 | Undoing the rigid motion recovers the day-0 decoder | median aligned decoding ≥ 0.95 | aligned ≤ raw |

Anything else is *neither*. If H197.1 fails (no drift), H197.2–4 get NO VERDICT. Behavioural accuracy on day 5 is reported.

## Commands

```
python -m experiments.spike197 run
python -m experiments.spike197 analyse
```

## Pre-verdict fix

The first run crashed before producing any result. The noise scale used each parameter's standard deviation, which is undefined (NaN) for the one-element readout bias, so every weight became NaN. For one-element parameters the noise is now scaled by |p|. Nothing else changed.

## Resume (no result had been produced)

Worker restarts killed the run twice before any automaton finished. `run` now writes each automaton's row as it completes and skips finished ones. Seeds are per automaton, so nothing changes in the measurement.

## Pre-verdict fix 2

The run stopped at one automaton with "SVD did not converge". A state present on day 0 was absent from the first half of the day-5 data, so its mean was NaN. The Procrustes fit now uses only the states present in that half. Finished automata are unaffected, and no verdict had been computed.
