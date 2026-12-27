# Spike 288: inert variables as negations: predicted failures of the codimension law in the ∧/⊕ basis at three variables (follows Spike 286 and P462)

**Date:** 2026-12-27 · **Status:** pre-registered (this commit, before any m = 3 ∧/⊕ count exists) · **Follows:** Spike 286 (P457), P462, the codimension theorem (P458).

## Question

In the ∧/∨ basis the codimension law deg_u N_s(f; u) = s − 1 − L(f) is a theorem (P458). In the ∧/⊕ basis, inert variables can buy negations: (y ⊕ ¬y) ⊕ ψ = ¬ψ, a "gadget" costing 2 leaves and 1 inert variable. At m = 2 this broke the bound only at s = L + 1 (P462).

The gadget model predicts more:
- Define L_¬(f) as the least number of relevant leaves when negations of subformulas are free.
- If L_⊕(f) − L_¬(f) ≥ 2, then a formula with L_¬ relevant leaves, k ≤ 2 gadgets (one per internal node needing negation) and a tautology block beats the law at s = L_⊕ + 2.
- If L_⊕ − L_¬ ≤ 1, the gadget never beats the law for s ≥ L_⊕ + 2.

The complexities are computed by dynamic programming over all 256 functions of 3 variables, without any count data:

| (L_⊕, L_¬) | number of functions |
|---|---|
| (5, 3) | 8 |
| (3, 2) | 12 |
| (4, 3) | 60 |
| (5, 4) | 48 |
| (6, 4) | 4 |
| (6, 5) | 16 |
| (1, 1), (2, 2), (3, 3), (4, 4), (5, 5) | 6, 18, 46, 28, 8 |

Only the 8 functions with (5, 3) are testable within s ≤ 7, at s = 7.

## Setup

- ∧/⊕ formulas over x₁, x₂, x₃ plus canonical fresh variables (first occurrence positive), s = 1…7.
- Exhaustive enumeration in C (`experiments/c/spike288_xor3.c`), sharded over tree shapes on 4 cores.
- L_⊕ and L_¬ come from the dynamic programme in `experiments/spike288.py`. L_⊕ is cross-checked against the counts: the least s with a fresh-free formula.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H288.1 | Gadget prediction: the 8 functions with (L_⊕, L_¬) = (5, 3) violate the law at s = 7, with deg_u P_{7,f} ≥ 2 > s − 1 − L_⊕ = 1 | All 8 have deg ≥ 2 | At least 4 of the 8 have deg = 1, i.e. obey the law |
| H288.2 | Cheap negation keeps the law: every non-constant f with L_⊕ − L_¬ ≤ 1 has deg = s − 1 − L_⊕ for all L_⊕ + 2 ≤ s ≤ 7 | 100% of such (s, f) pairs | ≥ 5% fail |
| H288.3 | OC1 positivity and CF9 log-concavity at m = 3 in the ∧/⊕ basis | No negative monomial coefficient, and all polynomials with ≥ 3 terms log-concave | Any negative coefficient, or ≥ 5% not log-concave |

Between the bounds is NEITHER.

**What a verdict means.**
- **H288.1 and H288.2 both hold:** the codimension law in a basis without absorbing values is governed by the complexity *with free negation*, plus the cost of the gadgets. Inert material is a computational resource, and the gadget model predicts exactly where.
- **H288.1 breaks:** gadgets are less useful than the model says.
- **H288.2 breaks:** something other than negation lets inert variables beat the law.

## Results

(to be filled after the run)
