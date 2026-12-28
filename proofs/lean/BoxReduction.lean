/-
  BoxReduction.lean (2026-12-28, Lean 4 core only, no Mathlib).

  The box-reduction lemma behind Theorem 15 (box case) and Theorem 17 of research/NETWORK_CODIMENSION.md:
  for integer inert weights v, every subset sum v·y (y ∈ {0,1}^u) lies in [-b, a]
  iff  (sum of positive parts) ≤ a  and  (sum of negative parts) ≤ b.
  The extreme subset sums are attained by y = [v_i > 0] and y = [v_i < 0].
-/
namespace BoxRed

/-- subset sum: y selects coordinates; a shorter y leaves the rest unselected -/
def dot : List Int → List Bool → Int
  | [], _ => 0
  | _ :: _, [] => 0
  | x :: xs, c :: cs => (if c then x else 0) + dot xs cs

def pos : List Int → Int
  | [] => 0
  | x :: xs => (if x > 0 then x else 0) + pos xs

def neg : List Int → Int
  | [] => 0
  | x :: xs => (if x < 0 then -x else 0) + neg xs

def argmax : List Int → List Bool
  | [] => []
  | x :: xs => decide (x > 0) :: argmax xs

def argmin : List Int → List Bool
  | [] => []
  | x :: xs => decide (x < 0) :: argmin xs

theorem pos_nonneg : ∀ v : List Int, 0 ≤ pos v
  | [] => by simp [pos]
  | x :: xs => by
      have h := pos_nonneg xs
      simp only [pos]; split <;> omega

theorem neg_nonneg : ∀ v : List Int, 0 ≤ neg v
  | [] => by simp [neg]
  | x :: xs => by
      have h := neg_nonneg xs
      simp only [neg]; split <;> omega

theorem dot_le_pos : ∀ (v : List Int) (y : List Bool), dot v y ≤ pos v
  | [], _ => by simp [dot, pos]
  | x :: xs, [] => by simp only [dot]; exact pos_nonneg (x :: xs)
  | x :: xs, c :: cs => by
      have h := dot_le_pos xs cs
      simp only [dot, pos]
      cases c <;> simp <;> split <;> omega

theorem neg_le_dot : ∀ (v : List Int) (y : List Bool), -neg v ≤ dot v y
  | [], _ => by simp [dot, neg]
  | x :: xs, [] => by
      simp only [dot]; have := neg_nonneg (x :: xs); omega
  | x :: xs, c :: cs => by
      have h := neg_le_dot xs cs
      simp only [dot, neg]
      cases c <;> simp <;> split <;> omega

theorem dot_argmax : ∀ v : List Int, dot v (argmax v) = pos v
  | [] => by simp [dot, argmax, pos]
  | x :: xs => by
      have h := dot_argmax xs
      simp only [argmax, dot, pos]
      by_cases hx : x > 0 <;> simp [hx] <;> omega

theorem dot_argmin : ∀ v : List Int, dot v (argmin v) = -neg v
  | [] => by simp [dot, argmin, neg]
  | x :: xs => by
      have h := dot_argmin xs
      simp only [argmin, dot, neg]
      by_cases hx : x < 0 <;> simp [hx] <;> omega

/-- Box reduction: all subset sums lie in [-b, a] iff pos v ≤ a and neg v ≤ b. -/
theorem box_reduction (v : List Int) (a b : Int) :
    (∀ y : List Bool, -b ≤ dot v y ∧ dot v y ≤ a) ↔ (pos v ≤ a ∧ neg v ≤ b) := by
  constructor
  · intro h
    have h1 := (h (argmax v)).2
    have h2 := (h (argmin v)).1
    rw [dot_argmax] at h1
    rw [dot_argmin] at h2
    exact ⟨h1, by omega⟩
  · intro ⟨ha, hb⟩ y
    have h1 := dot_le_pos v y
    have h2 := neg_le_dot v y
    exact ⟨by omega, by omega⟩

end BoxRed
