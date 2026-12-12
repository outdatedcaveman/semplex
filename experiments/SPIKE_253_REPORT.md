# Spike 253: Does a smaller output scale sharpen transformer selection? (a laziness lever, after P378 and P380)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- P380: transformer selection is flat (low β) over a smoothness energy, with no hidden structure.
- P378: in normalised MLPs, a larger output scale lowers β, as laziness does (P344).

**Prediction:** if transformers' low β is partly a laziness effect, then multiplying the readout by a small s (a richer regime) raises β, and a large s lowers it.

## Design

- **Training.** Spike 228's transformer and recipe (first 100 tasks of Spike 139, 5 seeds, Adam 3·10⁻³, 1,500 steps), with the final logit multiplied by s ∈ {0.25, 4}. Torch seed 25_300 for s = 0.25 and 25_301 for s = 4.
- **Baseline (s = 1).** Spike 228's completions.
- **Measured per arm:** β of the one-parameter total-variation law (fitted on all tasks), held-out ll of L_TV and L_MS, and seed agreement.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H253.1 | A small output scale sharpens selection | β_TV(0.25) ≥ 1.30 · β_TV(1) | β_TV(0.25) ≤ β_TV(1) |
| H253.2 | A large output scale flattens it | β_TV(4) ≤ 0.80 · β_TV(1) | β_TV(4) ≥ β_TV(1) |

Anything between the bounds is NEITHER.

**Guard:** an arm fitting fewer than 50% of runs gives NO VERDICT on its hypothesis.
