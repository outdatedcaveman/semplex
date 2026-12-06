/-
  Step 1 of `research/FLOW_PATH_NORM_DERIVATION.md`, made rigorous.

  The reduced flow moves each hidden unit j by a step of fixed length rⱼ in the direction of its
  (negative) gradient block. Here: in any real inner-product space, the step −(r/‖g‖)·g minimises the
  linearised change ⟪g, Δ⟫ over the ball ‖Δ‖ ≤ r, with minimum −r‖g‖. Applied block by block, the
  per-unit-normalised update minimises Σⱼ⟪gⱼ, Δⱼ⟫ subject to ‖Δⱼ‖ ≤ rⱼ for every j, i.e. it is
  steepest descent for the block norm maxⱼ ‖Δⱼ‖/rⱼ, whose minimum value is −Σⱼ rⱼ‖gⱼ‖, the dual
  (ℓ₁-over-blocks) norm of the gradient.
-/
import Mathlib.Analysis.InnerProductSpace.Basic

open scoped RealInnerProductSpace

namespace CerpMathlib

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

/-- Lower bound: no step in the ball of radius `r` decreases `⟪g, ·⟫` below `-r‖g‖`. -/
theorem inner_ge_neg_radius_norm (g Δ : E) {r : ℝ} (hΔ : ‖Δ‖ ≤ r) :
    -(r * ‖g‖) ≤ ⟪g, Δ⟫ := by
  have h1 : -(‖g‖ * ‖Δ‖) ≤ ⟪g, Δ⟫ := by
    have := abs_real_inner_le_norm g Δ
    linarith [neg_abs_le ⟪g, Δ⟫]
  have h2 : ‖g‖ * ‖Δ‖ ≤ ‖g‖ * r := mul_le_mul_of_nonneg_left hΔ (norm_nonneg g)
  linarith [mul_comm r ‖g‖]

/-- The normalised step `-(r/‖g‖)•g` has length `r` (for `g ≠ 0`, `r ≥ 0`). -/
theorem norm_normalised_step (g : E) (hg : g ≠ 0) {r : ℝ} (hr : 0 ≤ r) :
    ‖-(r / ‖g‖) • g‖ = r := by
  have hn : ‖g‖ ≠ 0 := norm_ne_zero_iff.mpr hg
  rw [norm_smul, norm_neg, Real.norm_eq_abs, abs_div, abs_of_nonneg hr, abs_norm]
  field_simp

/-- …and attains the lower bound. -/
theorem inner_normalised_step (g : E) (hg : g ≠ 0) (r : ℝ) :
    ⟪g, -(r / ‖g‖) • g⟫ = -(r * ‖g‖) := by
  have hn : ‖g‖ ≠ 0 := norm_ne_zero_iff.mpr hg
  rw [inner_smul_right, real_inner_self_eq_norm_sq]
  field_simp
  ring

/-- **Block steepest descent.** For blocks `g j` and radii `r j ≥ 0`, every block-feasible step
    has total linearised change at least `-Σ rⱼ‖gⱼ‖`, and the per-block normalised step attains it.
    This is exactly the reduced flow's per-unit-normalised update. -/
theorem block_steepest_descent {ι : Type*} [Fintype ι] (g : ι → E) (r : ι → ℝ)
    (hr : ∀ j, 0 ≤ r j) (hg : ∀ j, g j ≠ 0) :
    (∀ Δ : ι → E, (∀ j, ‖Δ j‖ ≤ r j) → -(∑ j, r j * ‖g j‖) ≤ ∑ j, ⟪g j, Δ j⟫) ∧
    (∀ j, ‖-(r j / ‖g j‖) • g j‖ = r j) ∧
    (∑ j, ⟪g j, -(r j / ‖g j‖) • g j⟫ = -(∑ j, r j * ‖g j‖)) := by
  refine ⟨fun Δ hΔ => ?_, fun j => norm_normalised_step (g j) (hg j) (hr j), ?_⟩
  · rw [← Finset.sum_neg_distrib]
    exact Finset.sum_le_sum fun j _ => inner_ge_neg_radius_norm (g j) (Δ j) (hΔ j)
  · rw [← Finset.sum_neg_distrib]
    exact Finset.sum_congr rfl fun j _ => inner_normalised_step (g j) (hg j) (r j)

end CerpMathlib
