# Spike 280: which discrete count do the components of a network's solution set see? Three candidates (Copy-Frobenius CF8; follows Spike 275)

**Date:** 2026-12-26 · **Status:** answered (pre-registered in 5f63395; verdicts below) · **Follows:** Spike 275 (P446): components = minimal first-layer pairs in only 64 of 128 classes.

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

`python -m experiments.spike280 run` → `experiments/results/spike280.json`. comp(f) reproduces Spike 275's values.

| ID | Verdict | Measured | Bar |
|---|---|---|---|
| H280.a | **BROKEN** | comp = t_a in 57 of 128 classes (44.5%) | held ≥ 90%, broken < 50% |
| H280.b | **NEITHER** | comp = t_b in 106 of 128 classes (82.8%) | held ≥ 90%, broken < 50% |
| H280.c | **NEITHER** | comp_Aut = c_Aut in 64 of 128 classes (50.0%) | held ≥ 90%, broken < 50% |

Three candidates were tested. None reached the 90% bar, so no multiplicity correction applies.

**Pattern of H280.b (gate types).** t_b counts whether f is realised as an AND-type composition, an OR-type composition, or both, so it is at most 2.
- Among the 110 classes with 1 or 2 components, comp = t_b in all but 4:
  - (1, 1) in 51 classes;
  - (2, 2) in 55 classes;
  - (2, 1) in 4 classes.
- The 18 classes with 3, 4 or 17 components cannot match by construction. There one gate type splits into several components: (3, 2) ×9, (4, 2) ×5, (4, 1) ×2, (3, 1) ×1, (17, 2) ×1.

**What it means.** At minimal width, the coarse topology of the solution set is mostly the gate type: a component is "f as an intersection of two half-spaces" or "f as a union of two half-spaces". It is not the first-layer pair, and not the first-layer pair modulo the task's symmetries (H280.c, 50%). The 18 classes where a gate type splits need a finer invariant; that is a lead for the next CF8 test, not a result.
