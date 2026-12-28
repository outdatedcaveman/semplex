/-
  DualCube.lean (2026-12-28, Lean 4 core only, omega).
  Cube case of Theorem 18' (research/RAZOR_LAW.md): over sign vectors y ∈ {−1, 1}^u, the largest value of v·y is
  the ℓ¹ norm Σ|v_i|, attained at y = sign(v).  So "correct for every sign pattern of the irrelevant inputs"
  is exactly "‖v‖₁ ≤ margin": the slack body of the symmetric cube is the ℓ¹ ball (p = 1).
-/
namespace DualCube

/-- signed sum: true ↦ +x, false ↦ −x; a shorter y treats the rest as +x -/
def sdot : List Int → List Bool → Int
  | [], _ => 0
  | x :: xs, [] => x + sdot xs []
  | x :: xs, c :: cs => (if c then x else -x) + sdot xs cs

def l1 : List Int → Int
  | [] => 0
  | x :: xs => (if x < 0 then -x else x) + l1 xs

def signs : List Int → List Bool
  | [] => []
  | x :: xs => decide (x ≥ 0) :: signs xs

theorem sdot_le_l1 : ∀ (v : List Int) (y : List Bool), sdot v y ≤ l1 v
  | [], _ => by simp [sdot, l1]
  | x :: xs, [] => by
      have h := sdot_le_l1 xs []
      simp only [sdot, l1]; split <;> omega
  | x :: xs, c :: cs => by
      have h := sdot_le_l1 xs cs
      simp only [sdot, l1]
      cases c <;> simp <;> split <;> omega

theorem sdot_signs : ∀ v : List Int, sdot v (signs v) = l1 v
  | [] => by simp [sdot, signs, l1]
  | x :: xs => by
      have h := sdot_signs xs
      simp only [signs, sdot, l1]
      by_cases hx : x ≥ 0 <;> simp [hx] <;> omega

/-- Dual-norm lemma (cube case): every signed sum is ≤ m iff ‖v‖₁ ≤ m. -/
theorem dual_cube (v : List Int) (m : Int) :
    (∀ y : List Bool, sdot v y ≤ m) ↔ l1 v ≤ m := by
  constructor
  · intro h; have := h (signs v); rw [sdot_signs] at this; exact this
  · intro h y; have := sdot_le_l1 v y; omega

end DualCube
