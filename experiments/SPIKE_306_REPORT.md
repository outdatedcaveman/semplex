# Spike 306: brute-force check of the restriction lemma behind Theorems 9–10 (∧/⊕, m = 2, s ≤ 5)

**Date:** 2026-12-27 · **Status:** pre-registered (no run yet) · **Follows:** Theorems 9–10 (P477, P482), Spikes 299 and 304.

## Question

The degree checks (Spikes 299, 304) test only Theorem 10's final statement. Its proof rests on a lemma about restrictions:
- for a formula φ computing f with d distinct inert variables, and any *admissible* restriction ρ (each inert variable set so its minority polarity is true; ties either way), collapsing maximal constant subtrees leaves a formula over relevant literals with k NOT gates (k = number of constant-1 blocks under ⊕) and r relevant leaves that computes f;
- and the removed leaves E = s − r satisfy E ≥ d + k and E ≥ 2k.

This spike checks the lemma itself, formula by formula and restriction by restriction.

## Setup

- **Formulas.** Every ∧/⊕ formula (plane binary tree) with s ≤ 5 literal leaves over x₁, x₂ and canonical fresh variables (first occurrence positive), computing a non-constant f(x₁, x₂) for every assignment of its fresh variables.
- **Restrictions.** Every admissible restriction of each such formula.
- **Per (φ, ρ) checks.**
  - (i) the collapsed formula, evaluated with its NOT gates, computes f;
  - (ii) E ≥ d + k;
  - (iii) E ≥ 2k;
  - (iv) r ≥ L_k(f), with L_k from Spike 299's frozen dynamic programme.
- **Script.** `python -m experiments.spike306 run` → `experiments/results/spike306.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H306.1 | The restriction lemma (checks i–iv) | zero violations over all (φ, ρ) | any violation |
| H306.2 | Theorem 10 per formula: d ≤ max over feasible k of [k + max(0, s − L_k − 2k − 1)] | zero violations | any violation |

**What a verdict means.**
- Broken: a step of the paper proof is wrong, and the counterexample is recorded.
- Held: the proof's central lemma is verified exhaustively in its smallest non-trivial range, not just its conclusion.

## Results

(none yet)
