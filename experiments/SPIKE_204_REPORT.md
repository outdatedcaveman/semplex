# Spike 204: Drift under turnover bursts: is it a rigid motion that preserves Nerode geometry?

**Date:** 2026-12-09 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 197 (P330: per-step weight noise during continued training did not make units drift, tuning correlation 0.95, so the geometry hypotheses got no verdict) and Sylte et al., *Nat Commun* 17, 12243 (2026). **Gaps:** F3, A12.

## Design

Spike 197's design, measures and criteria unchanged, except for the manipulation:
- **5 days.** Each day:
  1. A turnover burst: every parameter is perturbed at once by N(0, (0.15·std)²) (|p| for one-element parameters).
  2. Then 200 steps of retraining on the task (Adam 10⁻³, batch 64), which restores behaviour.
- **Seed** 20,400 + id.

Unit drift should now be substantial: the retraining finds a re-fitted code from a perturbed start.

## Hypotheses and kill criteria

These are Spike 197's, renumbered.

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H204.1 | (manipulation check) units drift | median unit-tuning correlation ≤ 0.5 | > 0.5 |
| H204.2 | Nerode geometry is preserved | geometry ρ ≥ 0.9 in ≥ 75% of automata | median ρ ≤ 0.6 |
| H204.3 | Drift is (near-)rigid | median R²_rot / R²_lin ≥ 0.9 | ≤ 0.7 |
| H204.4 | Undoing the rigid motion recovers the day-0 decoder | median aligned decoding ≥ 0.95 | aligned ≤ raw |

If H204.1 fails, H204.2–4 get NO VERDICT. Day-5 behaviour is reported.

## Commands

```
python -m experiments.spike204 run
python -m experiments.spike204 analyse
```
