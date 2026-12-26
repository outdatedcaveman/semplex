# Spike 278: the Lang–Weil constant of programs, at three variables (Copy-Frobenius CF2; follows Spike 274)

**Date:** 2026-12-26 · **Status:** answered (pre-registered in 5f63395; verdicts below) · **Follows:** Spike 274 (P445), whose Lang–Weil-constant test H274.2 was vacuous at m = 2.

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

Exhaustive enumeration with `experiments/c/spike278_formulas.c`:
- s = 1–6 single-process;
- s = 7 in 4 shards, about 31 CPU-min each, 1.89 × 10¹⁰ labelled trees;
- the shards were merged by the same logic as `spike278.run` into `experiments/results/spike278_raw/`;
- analysis `python -m experiments.spike278 analyse` → `experiments/results/spike278.json`.

L(f) was found for 238 of the 256 functions. The remaining 18 (parity-like) need more than 7 leaves. The distribution is L = 0: 2, 1: 6, 2: 24, 3: 64, 4: 30, 5: 80, 6: 32.

| ID | Verdict | Measured |
|---|---|---|
| H278.1 | **BROKEN** | All 6 scored (L, s) groups have unequal ratios lead/#min across orbits |
| H278.2 | **HELD** | deg_u = s − 1 − L(f) in all 470 tested (s, f) pairs |
| H278.3 | **HELD** | No negative monomial coefficient in any polynomial with ≥ 2 terms |
| H278.4 | **HELD** | 264 of 264 polynomials with ≥ 3 terms are log-concave |

Ratios lead/#min, by NPN orbit (orbit id = smallest truth table):

| group | orbit (example) → ratio |
|---|---|
| L3_s5 | AND₃-type (1) → 240; AND-OR-type (7) → 192 |
| L3_s6 | 2080 vs 1696 |
| L3_s7 | 21760 vs 17920 |
| L4_s6 | (27) → 232; (60) → 216 |
| L4_s7 | 2080 vs 1952 |
| L5_s7 | (6) → 364; (23) → 344; (25) → 339.2 |

- The ratio is constant within each orbit and differs between orbits by a factor of 1.05–1.25.
- For L = 3 the factor stays close to 1.2 across s: 1.25, 1.23, 1.21.

**What it means.**
- CF2's exponent law, complexity = codimension, now holds exactly at m = 2 and m = 3 for every size up to 7: 538 (s, f) pairs in total.
- Positivity and log-concavity replicate at m = 3.
- The Lang–Weil constant is **not** the number of minimal programs times a shape factor.
  - The top-dimensional components carry weights that depend on the minimal formulas' internal structure. For instance, AND₃-type formulas admit more top-degree "inert insertions" than AND-OR-type ones of equal size.
  - In Lang–Weil terms, the components are not all of "multiplicity one".
- A weighted count of minimal programs is needed. One candidate is #min weighted by the number of insertion sites of each absorption type. That would be a new pre-registration.
