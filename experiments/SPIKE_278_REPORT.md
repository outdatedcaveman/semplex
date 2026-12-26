# Spike 278: the Lang–Weil constant of programs, at three variables (Copy-Frobenius CF2; follows Spike 274)

**Date:** 2026-12-26 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 274 (P445), whose Lang–Weil-constant test H274.2 was vacuous at m = 2.

## Question

CF2 says that the leading coefficient of a program count is the number of top-dimensional components, i.e. the number of minimal programs, times a factor that depends only on the "shape" (L, s). At m = 2 this was forced by symmetry. At m = 3, functions with equal formula complexity L fall into different symmetry orbits: x∧y∧z and x∧(y∨z) both have L = 3. Here the claim can fail.

## Setup

Same model and canonical counting as Spike 274, with three relevant variables x₁, x₂, x₃:
- all 256 functions f of (x₁, x₂, x₃);
- s = 1…7 leaves;
- u extra variables, P_{s,f}(u) = Σ_i a_i 2^i (u)_i;
- L(f) is the minimal leaf count (0 for constants);
- #min(f) is the number of formulas with L(f) leaves.

Enumeration is exhaustive in C (`experiments/c/spike278_formulas.c`), sharded over tree shapes on 4 cores.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H278.1 | Lang–Weil constant: lead_u(P_{s,f}) / #min(f) depends only on (L, s) | Equal within every (L, s) group that contains ≥ 2 symmetry orbits, for all such groups | Unequal in ≥ 1 such group |
| H278.2 | Codimension replicates at m = 3 (H274.1) | deg_u P_{s,f} = s − 1 − L(f) for all f and all s with L(f) + 2 ≤ s ≤ 7 | Any violation |
| H278.3 | Cell-paving positivity replicates (H274.3) | All monomial coefficients ≥ 0 in every P with ≥ 2 terms | Any negative |
| H278.4 | Log-concavity replicates (H274.4) | Log-concave, no internal zeros, in every P with ≥ 3 terms | ≥ 5% fail |

There is no NEITHER zone for H278.1–3. For H278.4, between the bounds is NEITHER.
- H278.1 is scored only on groups with ≥ 2 orbits under the model's symmetry group: variable permutation, literal negation, and duality with output negation.
- Single-orbit groups are reported but not scored.

**What a verdict means.**
- **H278.1 holds:** the leading coefficient of a program count factors as (number of minimal programs) × (a universal shape factor), Lang–Weil's "number of components". That would be a counting law beyond Kozik's exponent.
- **H278.1 breaks:** the leading coefficient carries structure beyond the number of minimal programs, such as absorption contexts that depend on which literals sit where. CF2's constant then needs a weighted count.

## Results

(to be filled after the run)
