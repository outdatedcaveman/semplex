/-
  A graded Nerode lower bound for learned state representations.

  A learner represents automaton states by h : S → E (a metric space), updates them by letter maps
  F a : E → E with h (δ q a) = F a (h q), and reads outputs through ρ : E → ℝ by sign, with margin
  m (|ρ (h q)| ≥ m for every state). If every F a is Λ-Lipschitz and ρ is L-Lipschitz, then two
  states first told apart by a word of length k must be at least 2m / (L Λ^k) apart:

      2m ≤ L · Λ^k · dist (h q) (h q').

  So the smallest hidden distance a learner can use for a pair of states decays like Λ^(-k) with
  their Nerode separation depth k: the shape of the graded Myhill–Nerode geometry (P294, P297).
-/
import Mathlib.Topology.MetricSpace.Lipschitz

namespace CerpMathlib

/-- The state reached from `q` by reading `w`. -/
def runW {S A : Type} (δ : S → A → S) : S → List A → S
  | q, [] => q
  | q, a :: w => runW δ (δ q a) w

/-- Reading a word of length `k` stretches hidden distances by at most `Λ^k`. -/
theorem dist_run_le {S A E : Type} [PseudoMetricSpace E] (δ : S → A → S) (F : A → E → E)
    (Λ : NNReal) (hF : ∀ a, LipschitzWith Λ (F a)) (h : S → E) (hh : ∀ q a, h (δ q a) = F a (h q)) :
    ∀ (w : List A) (q q' : S),
      dist (h (runW δ q w)) (h (runW δ q' w)) ≤ (Λ : ℝ) ^ w.length * dist (h q) (h q')
  | [], q, q' => by simp [runW]
  | a :: w, q, q' => by
      have ih := dist_run_le δ F Λ hF h hh w (δ q a) (δ q' a)
      have h1 : dist (h (δ q a)) (h (δ q' a)) ≤ (Λ : ℝ) * dist (h q) (h q') := by
        rw [hh, hh]; exact (hF a).dist_le_mul _ _
      have hp : (0 : ℝ) ≤ (Λ : ℝ) ^ w.length := pow_nonneg Λ.coe_nonneg _
      simp only [runW, List.length_cons]
      calc dist (h (runW δ (δ q a) w)) (h (runW δ (δ q' a) w))
          ≤ (Λ : ℝ) ^ w.length * dist (h (δ q a)) (h (δ q' a)) := ih
        _ ≤ (Λ : ℝ) ^ w.length * ((Λ : ℝ) * dist (h q) (h q')) := mul_le_mul_of_nonneg_left h1 hp
        _ = (Λ : ℝ) ^ (w.length + 1) * dist (h q) (h q') := by ring

/-- Two reals of opposite sign, each at least `m` in absolute value, differ by at least `2m`. -/
theorem two_margin_le {x y m : ℝ} (hx : m ≤ |x|) (hy : m ≤ |y|) (hs : (0 ≤ x) ↔ ¬ (0 ≤ y)) :
    2 * m ≤ |x - y| := by
  by_cases h0 : 0 ≤ x
  · have hy0 : y < 0 := lt_of_not_le (hs.mp h0)
    rw [abs_of_nonneg h0] at hx; rw [abs_of_neg hy0] at hy
    have : 2 * m ≤ x - y := by linarith
    exact this.trans (le_abs_self _)
  · have hy0 : 0 ≤ y := by by_contra hc; exact h0 (hs.mpr hc)
    have hx0 : x < 0 := lt_of_not_le h0
    rw [abs_of_neg hx0] at hx; rw [abs_of_nonneg hy0] at hy
    have : 2 * m ≤ y - x := by linarith
    rw [abs_sub_comm]; exact this.trans (le_abs_self _)

/-- **Graded Nerode lower bound.** If a word `w` separates the outputs of `q` and `q'`, their
    hidden states are at least `2m / (L Λ^|w|)` apart. -/
theorem nerode_depth_lower_bound {S A E : Type} [PseudoMetricSpace E] (δ : S → A → S)
    (F : A → E → E) (Λ L : NNReal) (hF : ∀ a, LipschitzWith Λ (F a)) (h : S → E)
    (hh : ∀ q a, h (δ q a) = F a (h q)) (ρ : E → ℝ) (hρ : LipschitzWith L ρ) (m : ℝ)
    (hm : ∀ q, m ≤ |ρ (h q)|) (q q' : S) (w : List A)
    (hsep : (0 ≤ ρ (h (runW δ q w))) ↔ ¬ (0 ≤ ρ (h (runW δ q' w)))) :
    2 * m ≤ (L : ℝ) * (Λ : ℝ) ^ w.length * dist (h q) (h q') := by
  have h2 := two_margin_le (hm (runW δ q w)) (hm (runW δ q' w)) hsep
  have h3 : |ρ (h (runW δ q w)) - ρ (h (runW δ q' w))| ≤ (L : ℝ) * dist (h (runW δ q w)) (h (runW δ q' w)) := by
    rw [← Real.dist_eq]; exact hρ.dist_le_mul _ _
  have h4 := dist_run_le δ F Λ hF h hh w q q'
  have hL : (0 : ℝ) ≤ (L : ℝ) := L.coe_nonneg
  calc 2 * m ≤ |ρ (h (runW δ q w)) - ρ (h (runW δ q' w))| := h2
    _ ≤ (L : ℝ) * dist (h (runW δ q w)) (h (runW δ q' w)) := h3
    _ ≤ (L : ℝ) * ((Λ : ℝ) ^ w.length * dist (h q) (h q')) := mul_le_mul_of_nonneg_left h4 hL
    _ = (L : ℝ) * (Λ : ℝ) ^ w.length * dist (h q) (h q') := by ring

end CerpMathlib
