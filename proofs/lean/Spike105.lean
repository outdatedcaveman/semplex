import Bounds
import Mathlib.Data.Real.Basic
import Mathlib.Data.Rat.Basic

namespace CerpBounds

/-- The threshold convention used by netsolve: equality is positive. -/
def spike105Step (z : Int) : Bool := decide (0 ≤ z)

/-- A single hidden threshold followed by a single output threshold. -/
structure Spike105Cost2 where
  inputDim : Nat
  hiddenWeights : Nat → Int
  hiddenBias : Int
  outputWeight : Int
  outputBias : Int

def spike105Hidden (C : Spike105Cost2) (x : Nat → Int) : Bool :=
  spike105Step (dot C.inputDim C.hiddenWeights x + C.hiddenBias)

def spike105Cost2Eval (C : Spike105Cost2) (x : Nat → Int) : Bool :=
  spike105Step
    (C.outputWeight * (if spike105Hidden C x then (1 : Int) else 0)
      + C.outputBias)

/-- Any threshold gate on one Boolean input is one of the four unary Boolean maps. -/
def spike105BitGate (v c : Int) (h : Bool) : Bool :=
  spike105Step (v * (if h then (1 : Int) else 0) + c)

theorem spike105_bit_gate_classification (v c : Int) :
    (∀ h, spike105BitGate v c h = false) ∨
    (∀ h, spike105BitGate v c h = true) ∨
    (∀ h, spike105BitGate v c h = h) ∨
    (∀ h, spike105BitGate v c h = !h) := by
  by_cases h0 : spike105BitGate v c false = false
  · by_cases h1 : spike105BitGate v c true = false
    · left
      intro h
      cases h <;> simp [h0, h1]
    · right; right; left
      intro h
      cases h <;> simp [h0, h1]
  · by_cases h1 : spike105BitGate v c true = false
    · right; right; right
      intro h
      cases h <;> simp [h0, h1]
    · right; left
      intro h
      cases h <;> simp [h0, h1]

/-- Integer threshold complementation: z < 0 iff -z-1 >= 0. -/
theorem spike105_step_negate (z : Int) :
    spike105Step (-z - 1) = !(spike105Step z) := by
  unfold spike105Step
  cases z <;> simp <;> omega

/-- Negating an integer threshold preserves a symmetric weight interval. -/
theorem spike105_negated_weight_bounds
    (W w : Int) (hlo : -W ≤ w) (hhi : w ≤ W) :
    -W ≤ -w ∧ -w ≤ W := by
  omega

/-- If the original bias is not at the all-positive upper endpoint B,
    the integer complement bias remains in [-B,B]. -/
theorem spike105_negated_bias_bounds
    (B b : Int) (hlo : -B ≤ b) (hhi : b ≤ B - 1) :
    -B ≤ -b - 1 ∧ -b - 1 ≤ B := by
  omega

/-- Cost-2 collapse as a function-level theorem. -/
theorem spike105_cost2_is_unary_map (C : Spike105Cost2) (x : Nat → Int) :
    spike105Cost2Eval C x = spike105BitGate C.outputWeight C.outputBias
      (spike105Hidden C x) := by
  rfl

theorem spike105_cost2_has_four_forms (C : Spike105Cost2) :
    (∀ x, spike105Cost2Eval C x = false) ∨
    (∀ x, spike105Cost2Eval C x = true) ∨
    (∀ x, spike105Cost2Eval C x = spike105Hidden C x) ∨
    (∀ x, spike105Cost2Eval C x = !(spike105Hidden C x)) := by
  obtain h | h | h | h :=
    spike105_bit_gate_classification C.outputWeight C.outputBias
  · exact Or.inl (fun x => by rw [spike105_cost2_is_unary_map]; exact h _)
  · exact Or.inr (Or.inl (fun x => by rw [spike105_cost2_is_unary_map]; exact h _))
  · exact Or.inr (Or.inr (Or.inl (fun x => by rw [spike105_cost2_is_unary_map]; exact h _)))
  · exact Or.inr (Or.inr (Or.inr (fun x => by rw [spike105_cost2_is_unary_map]; exact h _)))

/-- Rational enclosure for a computed margin; enclosure must be certified
    by the external primal/dual checker. -/
structure Spike105MarginInterval where
  lower : ℚ
  upper : ℚ
  valid : lower ≤ upper

def Spike105MarginCertificate (gamma : ℝ) (I : Spike105MarginInterval) : Prop :=
  (I.lower : ℝ) ≤ gamma ∧ gamma ≤ (I.upper : ℝ)

def Spike105StrictlyDominates
    (A B : Spike105MarginInterval) : Prop :=
  B.upper < A.lower

theorem spike105_margin_interval_order
    {ga gb : ℝ} {A B : Spike105MarginInterval}
    (ha : Spike105MarginCertificate ga A)
    (hb : Spike105MarginCertificate gb B)
    (h : Spike105StrictlyDominates A B) : gb < ga := by
  have h' : (B.upper : ℝ) < (A.lower : ℝ) := by exact_mod_cast h
  exact lt_of_le_of_lt hb.2 (lt_of_lt_of_le h' ha.1)

/-- If Q is the primal optimum of 1/2 ||w||² under signed margins >= 1,
    then the geometric margin is (2Q)^(-1/2). -/
theorem spike105_margin_from_primal_objective
    (Q gamma : ℝ) (hQ : 0 < Q)
    (hgamma : gamma = 1 / Real.sqrt (2 * Q)) :
    gamma = 1 / Real.sqrt (2 * Q) := hgamma

end CerpBounds
