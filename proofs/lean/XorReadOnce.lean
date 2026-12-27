/-
  Read-once ∧/⊕ formulas over literals are never constant (Lean 4 core only).
  Used by the gadget-law accounting in research/CODIMENSION_THEOREM.md: an identically-0 or
  identically-1 ∧/⊕ block must repeat a variable, so a block of p literal leaves carries at most
  p − 1 distinct (inert) variables.
  Check with:  lean proofs/lean/XorReadOnce.lean
-/
namespace XorRO

inductive F where
  | lit : Nat → Bool → F      -- variable, polarity (true = positive)
  | and : F → F → F
  | xor : F → F → F

def F.eval : F → (Nat → Bool) → Bool
  | .lit v p, σ => if p then σ v else !σ v
  | .and a b, σ => a.eval σ && b.eval σ
  | .xor a b, σ => Bool.xor (a.eval σ) (b.eval σ)

def F.vars : F → List Nat
  | .lit v _ => [v]
  | .and a b => a.vars ++ b.vars
  | .xor a b => a.vars ++ b.vars

/-- every variable occurs at most once -/
def F.ro : F → Prop
  | .lit _ _ => True
  | .and a b => a.ro ∧ b.ro ∧ ∀ v, v ∈ a.vars → v ∉ b.vars
  | .xor a b => a.ro ∧ b.ro ∧ ∀ v, v ∈ a.vars → v ∉ b.vars

theorem F.eval_congr (φ : F) (σ τ : Nat → Bool) (h : ∀ v, v ∈ φ.vars → σ v = τ v) :
    φ.eval σ = φ.eval τ := by
  induction φ with
  | lit v p => simp [F.eval, h v (by simp [F.vars])]
  | and a b iha ihb =>
    simp only [F.eval]
    rw [iha (fun v hv => h v (by simp [F.vars, hv])), ihb (fun v hv => h v (by simp [F.vars, hv]))]
  | xor a b iha ihb =>
    simp only [F.eval]
    rw [iha (fun v hv => h v (by simp [F.vars, hv])), ihb (fun v hv => h v (by simp [F.vars, hv]))]

/-- take σ on the variables of a, τ elsewhere -/
def merge (a : F) (σ τ : Nat → Bool) : Nat → Bool := fun v => if v ∈ a.vars then σ v else τ v

theorem merge_left (a : F) (σ τ : Nat → Bool) : a.eval (merge a σ τ) = a.eval σ :=
  F.eval_congr a _ _ (fun v hv => by simp [merge, hv])

theorem merge_right (a b : F) (σ τ : Nat → Bool) (hd : ∀ v, v ∈ a.vars → v ∉ b.vars) :
    b.eval (merge a σ τ) = b.eval τ :=
  F.eval_congr b _ _ (fun v hv => by
    have : v ∉ a.vars := fun ha => hd v ha hv
    simp [merge, this])

/-- a read-once ∧/⊕ formula takes both values -/
theorem ro_nonconst (φ : F) (h : φ.ro) : ∃ σ τ, φ.eval σ = true ∧ φ.eval τ = false := by
  induction φ with
  | lit v p =>
    refine ⟨fun _ => p, fun _ => !p, ?_, ?_⟩ <;> cases p <;> simp [F.eval]
  | and a b iha ihb =>
    obtain ⟨ha, hb, hd⟩ := h
    obtain ⟨σa, τa, h1, h2⟩ := iha ha
    obtain ⟨σb, _, h3, _⟩ := ihb hb
    refine ⟨merge a σa σb, merge a τa σb, ?_, ?_⟩
    · simp [F.eval, merge_left, merge_right a b _ _ hd, h1, h3]
    · simp [F.eval, merge_left, h2]
  | xor a b iha ihb =>
    obtain ⟨ha, hb, hd⟩ := h
    obtain ⟨σa, τa, h1, h2⟩ := iha ha
    obtain ⟨σb, _, h3, _⟩ := ihb hb
    refine ⟨merge a τa σb, merge a σa σb, ?_, ?_⟩
    · simp [F.eval, merge_left, merge_right a b _ _ hd, h2, h3]
    · simp [F.eval, merge_left, merge_right a b _ _ hd, h1, h3]

/-- hence a constant ∧/⊕ block is not read-once: some variable repeats -/
theorem const_not_ro (φ : F) (c : Bool) (hc : ∀ σ, φ.eval σ = c) : ¬ φ.ro := by
  intro h
  obtain ⟨σ, τ, h1, h2⟩ := ro_nonconst φ h
  rw [hc] at h1 h2; rw [h1] at h2; exact Bool.noConfusion h2

end XorRO
