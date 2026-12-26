# Spike 280: which discrete count do the components of a network's solution set see? Three candidates (Copy-Frobenius CF8; follows Spike 275)

**Date:** 2026-12-26 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 275 (P446): components = minimal first-layer pairs in only 64 of 128 classes.

## Question

Spike 275 found that wall-components of the [2, 1] solution set equal the number of minimal first-layer circuits in half the cost-3 classes. Elsewhere, up to 1,422 circuits merge into 1–4 components.

CF8 survives only if some natural discrete count equals the number of components. Three candidates are pre-registered here, and each is scored separately. This is a fan-out over the options of one decision (AGENTS.md rule 4).

## Candidates (all modulo the order-8 group G of Spike 275)

- **(a) Partial gate types, t_a(f).** The number of G-orbits of the partial 2-input function Ψ restricted to the image cells, over all valid first layers. This records which gate, on which image shape, composes the hidden units.
- **(b) Total gate types, t_b(f).** The number of G-orbits of the total gate Ψ over all valid triples (g₁, g₂, Ψ). Examples: AND-type (a∧b up to input negations) versus OR-type.
- **(c) Circuits modulo the task's own symmetries.** c_Aut(f) and comp_Aut(f): both sides further quotiented by Aut(f), the input permutations and negations that fix f, acting on weights by permuting and negating input coordinates.
  - Expected to fail where c(f) is large. Aut(f) has at most 384 elements, so c = 1,422 cannot shrink to comp ≤ 4. It is included as the principled symmetry correction, not as a favourite.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H280.a | comp(f) = t_a(f) | ≥ 90% of the 128 classes | < 50% |
| H280.b | comp(f) = t_b(f) | ≥ 90% | < 50% |
| H280.c | comp_Aut(f) = c_Aut(f) | ≥ 90% | < 50% |

Between the bounds is NEITHER. Three candidates are tested, so a single HELD at the 90% bar is reported together with that multiplicity.

**What a verdict means.**
- One candidate holding names the discrete side of CF8's comparison: what "minimal program" means topologically.
- All three breaking leaves CF8 without a discrete partner at minimal width.

## Results

(to be filled after the run)
