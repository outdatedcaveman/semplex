/-
  OuterBox.lean (2026-12-28, Lean 4 core only, omega).
  Outer-box step of Theorem 23 (research/RAZOR_LAW.md): a unit [a·x + b + s ≥ 0] on Boolean relevant inputs x is
  constant once its shift s leaves the window (−pos a − b, neg a − b]: beyond it every relevant input gives the same
  output.  So in a minimal network (every unit needed) the slack region lies inside a box set by the unit's own
  weights, which is why compensation changes only lower-order terms of the razor.
-/
import BoxReduction
open BoxRed

namespace OuterBox

/-- shift too large: the unit is on for every relevant input -/
theorem const_on (a : List Int) (b s : Int) (h : s ≥ neg a - b) :
    ∀ x : List Bool, dot a x + b + s ≥ 0 := by
  intro x; have := neg_le_dot a x; omega

/-- shift too small: the unit is off for every relevant input -/
theorem const_off (a : List Int) (b s : Int) (h : s < -(pos a) - b) :
    ∀ x : List Bool, dot a x + b + s < 0 := by
  intro x; have := dot_le_pos a x; omega

/-- so a non-constant unit's admissible shifts lie in a window of width pos a + neg a (its ℓ¹ budget) -/
theorem window (a : List Int) (b s : Int)
    (hon : ∃ x, dot a x + b + s ≥ 0) (hoff : ∃ x, dot a x + b + s < 0) :
    -(pos a) - b ≤ s ∧ s < neg a - b := by
  obtain ⟨x1, h1⟩ := hon; obtain ⟨x2, h2⟩ := hoff
  have := dot_le_pos a x1; have := neg_le_dot a x2
  constructor <;> omega

end OuterBox
