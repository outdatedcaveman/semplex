# Spike 274: program counts as point counts: polynomiality, codimension, positivity and log-concavity on And/Or formulas (Copy-Frobenius CF1, CF2, CF9)

**Date:** 2026-12-26 · **Status:** pre-registered (this commit, before any run) · **Programme:** `research/COPY_FROBENIUS_PROGRAMME.md`, conjectures CF1, CF2 and CF9, first move 2.

## Question

CF2 ("complexity is codimension") says that counting programs by how many fresh, inert variables they may touch behaves like counting points by q. The count's degree drops by the task's complexity. Kozik's theorem gives this for And/Or trees in the double limit (size → ∞, then number of variables → ∞): p_k(f) ~ c_f · k^{−(L(f)+1)}. This spike tests the finite-size, exact version, and two structural predictions of CF1 and CF9 on the same counts.

## Model and counts

- **Formulas.** Plane binary trees with s leaves. Each internal node is ∧ or ∨. Each leaf is a literal: x₁, ¬x₁, x₂, ¬x₂, or a literal of an extra variable. This is the Catalan And/Or model of Kozik and of Chauvin–Flajolet–Gardy–Gittenberger, with size = number of leaves.
- **Task.** f ranges over all 16 Boolean functions of (x₁, x₂). A formula computes f if it equals f as a function of all its variables.
- **Count.** P_{s,f}(u) = the number of formulas with s leaves over x₁, x₂ and u extra variables that compute f. Fresh variables are canonically named in order of first appearance, with first occurrences positive. Then P_{s,f}(u) = Σ_i a_i(s,f) · 2^i · u(u−1)…(u−i+1), a polynomial in u, and the a_i are counted exactly.
- **Complexity.** L(f) is the minimal number of leaves of a formula over x₁, x₂ computing f, with L(constant) = 0 (Kozik's convention).
- **Range.** s = 1…7. Enumeration is exhaustive, in C, with early rejection on a subset of assignments followed by a full check.

## Hypotheses and kill criteria

| ID | Hypothesis (conjecture) | Held if | Broken if |
|---|---|---|---|
| H274.1 | Complexity is codimension at finite size (CF2) | deg_u P_{s,f} = s − 1 − L(f) for every f and every s with L(f) + 2 ≤ s ≤ 7 | Any such (s, f) violates it |
| H274.2 | Top-dimensional components are minimal programs (CF2, Lang–Weil constant) | For each (L, s) group, the ratio lead_u(P_{s,f}) / #min(f) is the same for every f with that L (#min = number of minimal formulas of f) | Some (L, s) group with ≥ 2 functions has two different ratios |
| H274.3 | Positivity: cell-paving form (CF1) | Every P_{s,f} with ≥ 2 nonzero coefficients has all monomial coefficients in u ≥ 0 | At least one negative monomial coefficient |
| H274.4 | Log-concavity of coefficients (CF9, Huh-type) | The absolute monomial coefficients of every P_{s,f} with ≥ 3 nonzero terms are log-concave with no internal zeros | ≥ 5% of those polynomials fail |

Anything between the bounds is NEITHER.
- Secondary measurements, reported without verdict:
  - log-concavity of the falling-factorial coefficients a_i·2^i;
  - positivity in the shifted basis q = u + 2, where q is the total number of variables.
- Constraint: (s, f) pairs with s < L(f) + 2 are excluded from H274.1, since no fresh variable can occur there.

**What a verdict means.**
- **H274.1.** If it holds, Kozik's codimension appears exactly at every finite size: the count's degree in u is a complexity invariant. If it breaks, CF2's finite form is wrong for the most favourable model.
- **H274.3 and H274.4.** These are genuine risks. Falling factorials have mixed signs, so positivity and log-concavity are not automatic.

## Results

(to be filled after the run)
