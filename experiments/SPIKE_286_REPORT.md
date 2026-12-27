# Spike 286: does cancellation break positivity? Formula counts with XOR gates (Occam Correspondence OC1, kill test)

**Date:** 2026-12-27 · **Status:** answered (pre-registered in 9647bf9; verdicts below) · **Programme:** OC1, the mixed-Tate thesis: program counts are polynomials in the inert variable with non-negative coefficients.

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

Exhaustive enumeration with `experiments/c/spike286_xor.c` (s ≤ 7; 3.9 × 10⁹ labelled trees at s = 7). Raw counts are in `experiments/results/spike286_raw/`; `python -m experiments.spike286 analyse` → `experiments/results/spike286.json`.

| ID | Verdict | Measured |
|---|---|---|
| H286.1 | **HELD** | 72 of 72 polynomials with ≥ 2 terms have all monomial coefficients in u ≥ 0 |
| H286.2 | **HELD** | 51 of 51 polynomials with ≥ 3 terms are log-concave with no internal zeros |

Degree (descriptive):
- **Non-constant f.** At s = 7, deg_u = s − 1 − L_⊕(f) for every one of the 14 non-constant f. L_⊕ is 1 for literals, 2 for AND-type and XOR-type, 3 for the OR-type functions, which need De Morgan through ⊕ with negated literals.
- **Constants.** The degree is higher: 6 for False and 5 for True, against s − 1 − L_⊕ = 4. With ⊕, inert blocks such as y ⊕ y cost no relevant leaves.

**What it means.** Cancellation (y ⊕ y = 0) does not break OC1. Counts in the ∧/⊕ basis are still polynomials in the inert variable with non-negative coefficients, and still log-concave. Three models and two bases now satisfy the mixed-Tate thesis:
- ∧/∨ formulas at m = 2 and m = 3;
- ∧/⊕ formulas at m = 2;
- the ⟨2,2,2⟩ decomposition variety.

The codimension law also carries over to the new basis for every non-constant function.
