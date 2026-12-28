/-
  No-compensation lemma behind Theorem 12 (research/NETWORK_CODIMENSION.md):
  in a [2,1] threshold network computing x₁ ⊕ x₂ on every inert slice, each hidden literal keeps
  its slice-0 table on every slice.  The inert inputs enter a unit only through an integer shift
  (c for unit a, d for unit b; c = β·y, d = δ·y), so the lemma is stated for arbitrary integer shifts.
  Core Lean only (omega).
-/
namespace NoComp

/-- AND gate, literals OR-type (a) and NAND-type (b) at slice 0.  If the network outputs XOR at the
    slice with shifts c, d, then both literals have their slice-0 tables at that slice. -/
theorem and_gate (a1 a2 t g1 g2 s c d : Int)
    (hOR : 0 < t ∧ t ≤ a1 ∧ t ≤ a2)
    (hNAND : s ≤ 0 ∧ s ≤ g1 ∧ s ≤ g2 ∧ g1 + g2 < s)
    (h01 : t ≤ a2 + c ∧ s ≤ g2 + d)
    (h10 : t ≤ a1 + c ∧ s ≤ g1 + d)
    (h00 : ¬ (t ≤ c ∧ s ≤ d))
    (h11 : ¬ (t ≤ a1 + a2 + c ∧ s ≤ g1 + g2 + d)) :
    (¬ t ≤ c) ∧ t ≤ a1 + c ∧ t ≤ a2 + c ∧ t ≤ a1 + a2 + c ∧
    s ≤ d ∧ s ≤ g1 + d ∧ s ≤ g2 + d ∧ ¬ (s ≤ g1 + g2 + d) := by
  omega

/-- OR gate, literals with one-point tables {10} (a) and {01} (b) at slice 0.  If the network outputs
    XOR at the slice, both literals keep their slice-0 tables. -/
theorem or_gate (a1 a2 t b1 b2 s c d : Int)
    (hA : ¬ 0 ≥ t ∧ a1 ≥ t ∧ ¬ a2 ≥ t ∧ ¬ a1 + a2 ≥ t)
    (hB : ¬ 0 ≥ s ∧ ¬ b1 ≥ s ∧ b2 ≥ s ∧ ¬ b1 + b2 ≥ s)
    (h10 : a1 + c ≥ t ∨ b1 + d ≥ s)
    (h01 : a2 + c ≥ t ∨ b2 + d ≥ s)
    (h00 : ¬ c ≥ t ∧ ¬ d ≥ s)
    (h11 : ¬ a1 + a2 + c ≥ t ∧ ¬ b1 + b2 + d ≥ s) :
    (a1 + c ≥ t ∧ ¬ a2 + c ≥ t) ∧ (¬ b1 + d ≥ s ∧ b2 + d ≥ s) := by
  omega

/-- Unit count: an OR-type unit (1 ≤ t ≤ min a₁ a₂) keeps its OR table under shift c iff
    t − min(a₁, a₂) ≤ c ≤ t − 1, i.e. its positive inert mass is ≤ p = t − 1 and its negative inert
    mass is ≤ n = min(a₁, a₂) − t (applied to the extreme shifts), with p + n = min(a₁, a₂) − 1. -/
theorem or_unit_slack (a1 a2 t c : Int) (_h : 1 ≤ t ∧ t ≤ a1 ∧ t ≤ a2) :
    ((¬ t ≤ c) ∧ t ≤ a1 + c ∧ t ≤ a2 + c ∧ t ≤ a1 + a2 + c) ↔
    (c ≤ t - 1 ∧ t - a1 ≤ c ∧ t - a2 ≤ c) := by
  omega

/-- The slack budget is min(a₁, a₂) − 1: the two bounds of `or_unit_slack` leave room for exactly
    min(a₁,a₂) − 1 units of total inert mass (positive plus negative). -/
theorem slack_budget (a1 a2 t : Int) (_h : 1 ≤ t ∧ t ≤ a1 ∧ t ≤ a2) :
    (t - 1) + (min a1 a2 - t) = min a1 a2 - 1 := by
  omega

end NoComp
