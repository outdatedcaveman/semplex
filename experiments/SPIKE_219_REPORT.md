# Spike 219: Does a learned association inherit its partner's circular geometry?

**Date:** 2026-12-11 · **Status:** pre-registered (this commit, before any run) · **Follows:** A11 (concept geometry from symmetry, C29: circles for cyclic families). **Prompted by:** Loggia et al., *Curr Biol* 2026, where macaques learned colour–shape pairs and the shape code in anterior IT and the temporal pole took on the colour circle's geometry. **Theory:** `research/UNIFIED_THEORY.md`. The cheapest description of a two-way association lets shape i and colour i share one hidden code, so the shapes should inherit the colours' circular geometry. **Gaps:** A11 (basin switch after Spikes 210–218 on U1).

## Design

- **Stimuli.** 8 shapes, given as one-hot inputs with no geometry. 8 colours at hue angles θ_k = 2πk/8, given as inputs (cos θ, sin θ).
- **Pairing.** A random bijection between shapes and colours per seed, so shape identity carries no circular order.
- **Input.** A 10-d vector: 8 shape units plus 2 colour units. Exactly one stimulus is present per trial.
- **Task.** Two-way association, as in the monkeys: cued with a shape, output the associated colour's label; cued with a colour, output the associated shape's label. The output is 16 unordered classes (one-hot labels), so the output imposes no circle.
- **Network.** An MLP 10 → 32 (tanh) → 32 (tanh) → 16, trained with Adam at lr 10⁻², 2,000 full-batch steps on the 16 trials, cross-entropy loss. Seeds 21_900 + s, 20 seeds per arm.
- **Measure.** Take the second-hidden-layer codes of the 8 shape cues. The *inheritance* score is the Spearman correlation between their pairwise Euclidean distances and the circular distances between the partner colours.
- **Arms:**
  - **A (circle):** as above, weight decay 0;
  - **B (no circle, control):** colours are also one-hot (an 18-d input), so no geometry is available to inherit;
  - **C (circle + weight decay 10⁻³):** the "cheaper description" arm.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H219.1 | Shapes inherit the partner circle | mean inheritance in A ≥ 0.50 | ≤ 0.20 |
| H219.2 | Inheritance needs a geometry to inherit | mean(A) − mean(B) ≥ 0.30 | ≤ 0.10 |
| H219.3 | A cheaper description (weight decay) strengthens inheritance | mean(C) − mean(A) ≥ 0.10 | ≤ 0 |

Anything between the two bounds is NEITHER. Only seeds that fit all 16 trials are used. If fewer than 10 seeds fit in any arm, that arm's hypotheses are NO VERDICT.

## Commands

```
python -m experiments.spike219 run
python -m experiments.spike219 analyse
```
