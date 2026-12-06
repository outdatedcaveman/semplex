/-
  Step 3 identity of `research/FLOW_PATH_NORM_DERIVATION.md`: for positively homogeneous units, the
  rescaling (a, w) ↦ (a/t, t·w), t > 0, leaves a two-layer network's function unchanged, and the
  minimum over such rescalings of the ℓ₂ weight cost (a² + ‖w‖²)/2 is the path-norm term |a|·‖w‖.
  Summed over units: weight decay on a homogeneous two-layer net minimises, over its rescaling
  orbit, exactly the ℓ₁ path norm Σⱼ |aⱼ| ‖wⱼ‖. Stated for the scalar magnitudes x = |a|, y = ‖w‖.
-/
import Mathlib.Analysis.SpecialFunctions.Pow.Real

namespace CerpMathlib

/-- AM–GM along the rescaling orbit: `x·y ≤ ((x/t)² + (t·y)²)/2` for every `t ≠ 0`. -/
theorem path_le_rescaled_l2 (x y t : ℝ) (ht : t ≠ 0) :
    x * y ≤ ((x / t) ^ 2 + (t * y) ^ 2) / 2 := by
  have key : 0 ≤ (x / t - t * y) ^ 2 := sq_nonneg _
  have hxt : x / t * (t * y) = x * y := by field_simp; ring
  nlinarith [key, hxt]

/-- Equality is attained on the orbit: with `t = √(x/y)` (for `x, y > 0`) the rescaled ℓ₂ cost
    equals the path-norm term. -/
theorem rescaled_l2_attains_path (x y : ℝ) (hx : 0 < x) (hy : 0 < y) :
    ∃ t : ℝ, 0 < t ∧ ((x / t) ^ 2 + (t * y) ^ 2) / 2 = x * y := by
  refine ⟨Real.sqrt (x / y), Real.sqrt_pos.mpr (div_pos hx hy), ?_⟩
  have hs : Real.sqrt (x / y) ^ 2 = x / y := Real.sq_sqrt (div_pos hx hy).le
  rw [div_pow, mul_pow, hs]
  field_simp
  ring

/-- Summed over units: for every choice of nonzero rescalings, the ℓ₂ weight cost is at least the
    ℓ₁ path norm `Σⱼ xⱼ yⱼ`, and some choice attains it (all `xⱼ, yⱼ > 0`). -/
theorem path_norm_eq_min_rescaled_l2 {ι : Type*} [Fintype ι] (x y : ι → ℝ)
    (hx : ∀ j, 0 < x j) (hy : ∀ j, 0 < y j) :
    (∀ t : ι → ℝ, (∀ j, t j ≠ 0) →
        ∑ j, x j * y j ≤ ∑ j, ((x j / t j) ^ 2 + (t j * y j) ^ 2) / 2) ∧
    ∃ t : ι → ℝ, (∀ j, 0 < t j) ∧ ∑ j, ((x j / t j) ^ 2 + (t j * y j) ^ 2) / 2 = ∑ j, x j * y j := by
  refine ⟨fun t ht => Finset.sum_le_sum fun j _ => path_le_rescaled_l2 (x j) (y j) (t j) (ht j), ?_⟩
  choose t ht heq using fun j => rescaled_l2_attains_path (x j) (y j) (hx j) (hy j)
  exact ⟨t, ht, Finset.sum_congr rfl fun j _ => heq j⟩

end CerpMathlib
