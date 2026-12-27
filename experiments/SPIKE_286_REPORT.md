# Spike 286: does cancellation break positivity? Formula counts with XOR gates (Occam Correspondence OC1, kill test)

**Date:** 2026-12-27 · **Status:** pre-registered (this commit, before any run) · **Programme:** OC1, the mixed-Tate thesis: program counts are polynomials in the inert variable with non-negative coefficients.

## Question

OC1's evidence so far is And/Or formulas (P445, P449) and ⟨2,2,2⟩ (P448). The programme names XOR as the natural threat: with ⊕ gates, y ⊕ y = 0 makes inert insertions cheap and could make counts cancel into negative monomial coefficients.

## Setup

- **Model.** As in Spike 274, but internal nodes are ∧ or ⊕ (XOR), so {∧, ⊕, literals} is a complete basis. Leaves are the literals of x₁, x₂ and of canonical fresh variables (first occurrence positive).
- **Count.** P_{s,f}(u) = Σ_i a_i 2^i (u)_i for all 16 functions of (x₁, x₂), s = 1…7.
- **Enumeration.** Exhaustive in C (`experiments/c/spike286_xor.c`).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H286.1 | OC1 positivity survives cancellation | Every P_{s,f} with ≥ 2 nonzero coefficients has all monomial coefficients in u ≥ 0 | At least one negative coefficient |
| H286.2 | Log-concavity survives (CF9) | Absolute monomial coefficients log-concave with no internal zeros in every P with ≥ 3 terms | ≥ 5% fail |

Between the bounds is NEITHER (H286.2 only). Also reported: the degree in u compared with s − 1 − L_⊕(f), where L_⊕ is the minimal leaf count in the ∧/⊕ basis. This is descriptive: the inert-insertion economy differs under ⊕.

**What a verdict means.** H286.1 breaking refutes OC1 as a universal thesis: some models of computation have counts that are not cell-paving. H286.1 holding extends OC1 to a basis with cancellation.

## Results

(to be filled after the run)
