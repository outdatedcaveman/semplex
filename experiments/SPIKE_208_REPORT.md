# Spike 208: Drift under a changing input distribution

**Date:** 2026-12-09 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 197 and 204 (P330, P333: weight noise and turnover bursts did not make GRU units drift; tuning stays 0.95–0.97). Sylte et al. 2026 observed drift in animals whose experience keeps changing. **Gaps:** F3, A12.

## Design

Spike 197's measures and criteria. The manipulation is now the *data*, not the weights:
- 5 days × 600 steps of continued training on the same automaton (Adam 10⁻³, batch 64).
- Each day's letters are drawn from that day's distribution p ~ Dirichlet(1,…,1). The rules stay fixed; the experienced statistics change.
- No weight noise. Seed 20,800 + id.
- Day-0 and day-5 states are measured on the same uniform-letter test sequences.

## Hypotheses and kill criteria

These are Spike 197's, renumbered.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H208.1 | (manipulation check) units drift | median unit-tuning correlation ≤ 0.5 | > 0.5 |
| H208.2 | Nerode geometry is preserved | geometry ρ ≥ 0.9 in ≥ 75% of automata | median ρ ≤ 0.6 |
| H208.3 | Drift is (near-)rigid | median R²_rot / R²_lin ≥ 0.9 | ≤ 0.7 |
| H208.4 | Undoing the rigid motion recovers the day-0 decoder | median aligned decoding ≥ 0.95 | aligned ≤ raw |

If H208.1 fails, H208.2–4 get NO VERDICT.

## Commands

```
python -m experiments.spike208 run
python -m experiments.spike208 analyse
```
