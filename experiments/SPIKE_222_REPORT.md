# Spike 222: Is β set by the initial weight scale (β ∝ a⁻²)? A derivation test

**Date:** 2026-12-11 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 221 (P351: β ≈ 3.3 across optimiser, width and activation in the rich regime), Spike 215 (P345: β is not a recruitment probability), P296 (on the rescaling orbit, minimal ℓ₂ weight cost = ℓ₁ path norm). **Gaps:** U1, E2.

## The candidate derivation

Training is deterministic, so P(f) is the initial Gaussian measure of the basin that ends at f (`research/DERIVATION_SELECTION_LAW.md`, Step 0).
- If the basin's measure is dominated by the cheapest weights that realise f, then log P(f) ≈ −min‖w‖²/(2a²).
- On the rescaling orbit, the minimal squared weight norm is twice the path norm (P296).
- So log P(f) ≈ −PN(f)/a², i.e. **β = c/a²** with c of order 1.
- At a = 0.5 this gives β ≈ 4c, and 3.3 is measured. This also explains why β is flat in width (P345) and across optimisers (P351): the first-layer scale a was 0.5 throughout.

The prediction is exact in form and testable: **β ∝ a⁻²**.

## Design

- **Training.** Spike 215's GD trainer (rich, α = 1, width 32, readout std 0.5, 4,000 steps, lr 0.3, tanh), Spike 139's 200 tasks at n = 4, 10 seeds. The only change: first-layer weights and biases are initialised with std a ∈ {0.25, 0.35, 0.5, 0.7, 1.0}, numpy seed 22_200 + round(100·a).
- **Law.** P ∝ exp(−β·PN), with Spike 217's tanh-dictionary path norms. β is fitted per a on all tasks using fitted nets only. The kernel gain is also reported (PN + K versus PN).
- **Fit.** The slope s of log β against log a, by least squares over the five a.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H222.1 | β falls with the initial scale | s ≤ −0.5 | s ≥ 0 |
| H222.2 | The derived exponent: β ∝ a⁻² | s ∈ [−2.5, −1.5] | s outside [−3.5, −0.5] |
| H222.3 | The constant is of order 1: c = β·a² at a = 0.5 lies in [0.5, 2] | c ∈ [0.5, 2] | c < 0.25 or c > 4 |

Anything between the two bounds is NEITHER.

**Confound named in advance.** A larger a saturates tanh and makes training lazier, which by P351 also lowers β. The kernel gain is reported per a so the two can be told apart: if the kernel gain rises sharply with a, a steep slope may be laziness rather than the init measure.
