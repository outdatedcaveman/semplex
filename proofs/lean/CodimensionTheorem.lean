/-
  Finite-size codimension theorem for And/Or formulas (research/CODIMENSION_THEOREM.md, claim P458).
  Lean 4 core only (no Mathlib). Check with:  lean proofs/lean/CodimensionTheorem.lean

  What is machine-checked here:
  (A) `restriction_bound`: a formula computing a non-constant f yields a relevant-only formula
      computing f with at most as many leaves as the original has relevant leaves.
      Hence L(f) ≤ s − F  (F = number of fresh leaves).
  (B) `fresh_block_bound`: if moreover the fresh variables are pairwise distinct (`Lin`) and at
      least one fresh leaf occurs, there is a relevant-only formula computing f with at most
      (relevant leaves − 1) leaves. Hence L(f) ≤ s − F − 1 in that case.
  (C) `linear_allfresh_not_const`: a formula all of whose leaves are distinct fresh variables
      computes no constant (the constant case of the theorem).
  (D) `lower_bound`: ψ ∧ taut t computes what ψ computes, has leaves ψ + t leaves and uses the
      fresh variables 0, …, t−2.
  (E) `codim_upper`: φ computes a non-constant f and uses ≥ 1 distinct fresh variable ⇒ some
      relevant-only ψ computes f with leaves ψ + dc φ + 1 ≤ leaves φ, i.e. dc φ ≤ s − 1 − L(f).
      `codim_upper_const`: a formula computing a constant has dc φ + 1 ≤ leaves φ.
      Together with (D) this is the full codimension theorem (P458); dc = number of distinct fresh
      variables, via a self-contained `dedup`.
-/

inductive Fm where
  | rel : Nat → Bool → Fm
  | fr  : Nat → Bool → Fm
  | and : Fm → Fm → Fm
  | or  : Fm → Fm → Fm

namespace Fm

def eval (ρ σ : Nat → Bool) : Fm → Bool
  | rel i n => ρ i != n
  | fr j n  => σ j != n
  | and a b => a.eval ρ σ && b.eval ρ σ
  | or a b  => a.eval ρ σ || b.eval ρ σ

def leaves : Fm → Nat
  | rel _ _ => 1
  | fr _ _  => 1
  | and a b => a.leaves + b.leaves
  | or a b  => a.leaves + b.leaves

def rl : Fm → Nat
  | rel _ _ => 1
  | fr _ _  => 0
  | and a b => a.rl + b.rl
  | or a b  => a.rl + b.rl

def fl : Fm → Nat
  | rel _ _ => 0
  | fr _ _  => 1
  | and a b => a.fl + b.fl
  | or a b  => a.fl + b.fl

def fv : Fm → List Nat
  | rel _ _ => []
  | fr j _  => [j]
  | and a b => a.fv ++ b.fv
  | or a b  => a.fv ++ b.fv

/-- relevant-only formulas -/
def RelOnly : Fm → Prop
  | rel _ _ => True
  | fr _ _  => False
  | and a b => a.RelOnly ∧ b.RelOnly
  | or a b  => a.RelOnly ∧ b.RelOnly

/-- fresh-linear: no fresh variable occurs twice -/
def Lin : Fm → Prop
  | rel _ _ => True
  | fr _ _  => True
  | and a b => a.Lin ∧ b.Lin ∧ ∀ j, j ∈ a.fv → j ∉ b.fv
  | or a b  => a.Lin ∧ b.Lin ∧ ∀ j, j ∈ a.fv → j ∉ b.fv

theorem leaves_eq (φ : Fm) : φ.leaves = φ.rl + φ.fl := by
  induction φ with
  | rel => rfl
  | fr => rfl
  | and a b iha ihb => simp only [leaves, rl, fl, iha, ihb]; omega
  | or a b iha ihb => simp only [leaves, rl, fl, iha, ihb]; omega

theorem relonly_eval (φ : Fm) (h : φ.RelOnly) (ρ σ σ' : Nat → Bool) :
    φ.eval ρ σ = φ.eval ρ σ' := by
  induction φ with
  | rel => rfl
  | fr => exact absurd h id
  | and a b iha ihb => simp only [eval, iha h.1, ihb h.2]
  | or a b iha ihb => simp only [eval, iha h.1, ihb h.2]

theorem eval_congr (φ : Fm) (ρ σ σ' : Nat → Bool) (h : ∀ j, j ∈ φ.fv → σ j = σ' j) :
    φ.eval ρ σ = φ.eval ρ σ' := by
  induction φ with
  | rel => rfl
  | fr j n => simp only [eval, h j (by simp [fv])]
  | and a b iha ihb =>
    simp only [eval]
    rw [iha (fun j hj => h j (by simp [fv, hj])), ihb (fun j hj => h j (by simp [fv, hj]))]
  | or a b iha ihb =>
    simp only [eval]
    rw [iha (fun j hj => h j (by simp [fv, hj])), ihb (fun j hj => h j (by simp [fv, hj]))]

/-- combinators for simplifying a conjunction / disjunction of restriction results -/
def andR : Sum Bool Fm → Sum Bool Fm → Sum Bool Fm
  | .inl false, _ => .inl false
  | .inl true, r => r
  | .inr _, .inl false => .inl false
  | .inr x, .inl true => .inr x
  | .inr x, .inr y => .inr (and x y)

def orR : Sum Bool Fm → Sum Bool Fm → Sum Bool Fm
  | .inl true, _ => .inl true
  | .inl false, r => r
  | .inr _, .inl true => .inl true
  | .inr x, .inl false => .inr x
  | .inr x, .inr y => .inr (or x y)

/-- restriction by an assignment of all fresh variables, with constant simplification -/
def restr (σ : Nat → Bool) : Fm → Sum Bool Fm
  | rel i n => .inr (rel i n)
  | fr j n  => .inl (σ j != n)
  | and a b => andR (a.restr σ) (b.restr σ)
  | or a b  => orR (a.restr σ) (b.restr σ)

/-- specification of a restriction result r for a function v with relevant-leaf budget n -/
def Spec (σ : Nat → Bool) (r : Sum Bool Fm) (v : (Nat → Bool) → Bool) (n : Nat) : Prop :=
  (∀ c, r = .inl c → ∀ ρ, v ρ = c) ∧
  (∀ ψ, r = .inr ψ → ψ.RelOnly ∧ ψ.leaves ≤ n ∧ ∀ ρ, v ρ = ψ.eval ρ σ)

theorem andR_spec (σ : Nat → Bool) (ra rb : Sum Bool Fm) (va vb : (Nat → Bool) → Bool) (na nb : Nat)
    (ha : Spec σ ra va na) (hb : Spec σ rb vb nb) :
    Spec σ (andR ra rb) (fun ρ => va ρ && vb ρ) (na + nb) := by
  obtain ⟨ha1, ha2⟩ := ha
  obtain ⟨hb1, hb2⟩ := hb
  rcases ra with ca | x <;> rcases rb with cb | y
  · cases ca <;> cases cb <;>
      exact ⟨fun c h ρ => by simp [andR] at h; simp [ha1 _ rfl ρ, hb1 _ rfl ρ, h],
             fun ψ h => by simp [andR] at h⟩
  · cases ca
    · exact ⟨fun c h ρ => by simp [andR] at h; simp [ha1 _ rfl ρ, h], fun ψ h => by simp [andR] at h⟩
    · refine ⟨fun c h => by simp [andR] at h, fun ψ h => ?_⟩
      simp [andR] at h; subst h
      obtain ⟨g1, g2, g3⟩ := hb2 _ rfl
      exact ⟨g1, by omega, fun ρ => by simp [ha1 _ rfl ρ, g3 ρ]⟩
  · cases cb
    · exact ⟨fun c h ρ => by simp [andR] at h; simp [hb1 _ rfl ρ, h], fun ψ h => by simp [andR] at h⟩
    · refine ⟨fun c h => by simp [andR] at h, fun ψ h => ?_⟩
      simp [andR] at h; subst h
      obtain ⟨g1, g2, g3⟩ := ha2 _ rfl
      exact ⟨g1, by omega, fun ρ => by simp [hb1 _ rfl ρ, g3 ρ]⟩
  · refine ⟨fun c h => by simp [andR] at h, fun ψ h => ?_⟩
    simp [andR] at h; subst h
    obtain ⟨g1, g2, g3⟩ := ha2 _ rfl
    obtain ⟨k1, k2, k3⟩ := hb2 _ rfl
    exact ⟨⟨g1, k1⟩, by simp only [leaves]; omega, fun ρ => by simp [eval, g3 ρ, k3 ρ]⟩

theorem orR_spec (σ : Nat → Bool) (ra rb : Sum Bool Fm) (va vb : (Nat → Bool) → Bool) (na nb : Nat)
    (ha : Spec σ ra va na) (hb : Spec σ rb vb nb) :
    Spec σ (orR ra rb) (fun ρ => va ρ || vb ρ) (na + nb) := by
  obtain ⟨ha1, ha2⟩ := ha
  obtain ⟨hb1, hb2⟩ := hb
  rcases ra with ca | x <;> rcases rb with cb | y
  · cases ca <;> cases cb <;>
      exact ⟨fun c h ρ => by simp [orR] at h; simp [ha1 _ rfl ρ, hb1 _ rfl ρ, h],
             fun ψ h => by simp [orR] at h⟩
  · cases ca
    · refine ⟨fun c h => by simp [orR] at h, fun ψ h => ?_⟩
      simp [orR] at h; subst h
      obtain ⟨g1, g2, g3⟩ := hb2 _ rfl
      exact ⟨g1, by omega, fun ρ => by simp [ha1 _ rfl ρ, g3 ρ]⟩
    · exact ⟨fun c h ρ => by simp [orR] at h; simp [ha1 _ rfl ρ, h], fun ψ h => by simp [orR] at h⟩
  · cases cb
    · refine ⟨fun c h => by simp [orR] at h, fun ψ h => ?_⟩
      simp [orR] at h; subst h
      obtain ⟨g1, g2, g3⟩ := ha2 _ rfl
      exact ⟨g1, by omega, fun ρ => by simp [hb1 _ rfl ρ, g3 ρ]⟩
    · exact ⟨fun c h ρ => by simp [orR] at h; simp [hb1 _ rfl ρ, h], fun ψ h => by simp [orR] at h⟩
  · refine ⟨fun c h => by simp [orR] at h, fun ψ h => ?_⟩
    simp [orR] at h; subst h
    obtain ⟨g1, g2, g3⟩ := ha2 _ rfl
    obtain ⟨k1, k2, k3⟩ := hb2 _ rfl
    exact ⟨⟨g1, k1⟩, by simp only [leaves]; omega, fun ρ => by simp [eval, g3 ρ, k3 ρ]⟩

/-- the restriction is semantically faithful and produces short relevant-only formulas -/
theorem restr_spec (σ : Nat → Bool) (φ : Fm) :
    Spec σ (φ.restr σ) (fun ρ => φ.eval ρ σ) φ.rl := by
  induction φ with
  | rel i n =>
    refine ⟨fun c h => by simp [restr] at h, fun ψ h => ?_⟩
    simp only [restr, Sum.inr.injEq] at h
    subst h
    exact ⟨trivial, Nat.le_refl _, fun _ => rfl⟩
  | fr j n =>
    refine ⟨fun c h ρ => ?_, fun ψ h => by simp [restr] at h⟩
    simp only [restr, Sum.inl.injEq] at h
    simp [eval, h]
  | and a b iha ihb => exact andR_spec σ _ _ _ _ _ _ iha ihb
  | or a b iha ihb => exact orR_spec σ _ _ _ _ _ _ iha ihb

def Computes (φ : Fm) (f : (Nat → Bool) → Bool) : Prop := ∀ ρ σ, φ.eval ρ σ = f ρ
def NonConst (f : (Nat → Bool) → Bool) : Prop := ∃ ρ₁ ρ₂, f ρ₁ ≠ f ρ₂

/-- (A) the restriction bound: L(f) ≤ number of relevant leaves -/
theorem restriction_bound (φ : Fm) (f : (Nat → Bool) → Bool)
    (hc : φ.Computes f) (hn : NonConst f) :
    ∃ ψ : Fm, ψ.RelOnly ∧ ψ.Computes f ∧ ψ.leaves ≤ φ.rl := by
  let σ : Nat → Bool := fun _ => false
  obtain ⟨h1, h2⟩ := restr_spec σ φ
  obtain ⟨ρ₁, ρ₂, hne⟩ := hn
  cases hr : φ.restr σ with
  | inl c =>
    exfalso; apply hne
    have k1 : φ.eval ρ₁ σ = c := h1 c hr ρ₁
    have k2 : φ.eval ρ₂ σ = c := h1 c hr ρ₂
    rw [← hc ρ₁ σ, ← hc ρ₂ σ, k1, k2]
  | inr ψ =>
    obtain ⟨g1, g2, g3⟩ := h2 ψ hr
    have g3' : ∀ ρ, φ.eval ρ σ = ψ.eval ρ σ := fun ρ => g3 ρ
    refine ⟨ψ, g1, fun ρ τ => ?_, g2⟩
    rw [relonly_eval ψ g1 ρ τ σ, ← g3' ρ, hc ρ σ]

/-- read-once all-fresh formulas take every value -/
theorem allfresh_any (φ : Fm) (hl : φ.Lin) (hr : φ.rl = 0) (ρ : Nat → Bool) :
    ∀ c : Bool, ∃ σ, φ.eval ρ σ = c := by
  induction φ with
  | rel => simp [rl] at hr
  | fr j n => intro c; exact ⟨fun _ => c != n, by cases c <;> cases n <;> rfl⟩
  | and a b iha ihb =>
    obtain ⟨la, lb, dj⟩ := hl
    have ra : a.rl = 0 := by simp only [rl] at hr; omega
    have rb : b.rl = 0 := by simp only [rl] at hr; omega
    intro c
    obtain ⟨σa, ea⟩ := iha la ra c
    obtain ⟨σb, eb⟩ := ihb lb rb c
    let σ : Nat → Bool := fun j => if j ∈ a.fv then σa j else σb j
    refine ⟨σ, ?_⟩
    have hA : a.eval ρ σ = a.eval ρ σa :=
      eval_congr a ρ σ σa (fun j hj => by simp [σ, hj])
    have hB : b.eval ρ σ = b.eval ρ σb :=
      eval_congr b ρ σ σb (fun j hj => by
        have : j ∉ a.fv := fun h => dj j h hj
        simp [σ, this])
    simp only [eval, hA, hB, ea, eb]; cases c <;> rfl
  | or a b iha ihb =>
    obtain ⟨la, lb, dj⟩ := hl
    have ra : a.rl = 0 := by simp only [rl] at hr; omega
    have rb : b.rl = 0 := by simp only [rl] at hr; omega
    intro c
    obtain ⟨σa, ea⟩ := iha la ra c
    obtain ⟨σb, eb⟩ := ihb lb rb c
    let σ : Nat → Bool := fun j => if j ∈ a.fv then σa j else σb j
    refine ⟨σ, ?_⟩
    have hA : a.eval ρ σ = a.eval ρ σa :=
      eval_congr a ρ σ σa (fun j hj => by simp [σ, hj])
    have hB : b.eval ρ σ = b.eval ρ σb :=
      eval_congr b ρ σ σb (fun j hj => by
        have : j ∉ a.fv := fun h => dj j h hj
        simp [σ, this])
    simp only [eval, hA, hB, ea, eb]; cases c <;> rfl

/-- for an all-fresh subformula, the restriction is the constant it evaluates to -/
theorem restr_allfresh (σ : Nat → Bool) (φ : Fm) (hr : φ.rl = 0) :
    ∃ c, φ.restr σ = .inl c := by
  obtain ⟨h1, h2⟩ := restr_spec σ φ
  cases h : φ.restr σ with
  | inl c => exact ⟨c, rfl⟩
  | inr ψ =>
    obtain ⟨g1, g2, _⟩ := h2 ψ h
    exfalso
    have : ψ.leaves = 0 := by omega
    have hpos : ∀ χ : Fm, 0 < χ.leaves := by
      intro χ; induction χ with
      | rel => simp [leaves]
      | fr => simp [leaves]
      | and a b iha _ => simp only [leaves]; omega
      | or a b iha _ => simp only [leaves]; omega
    have := hpos ψ; omega

/-- the fresh-block step, by induction -/
theorem block_step (φ : Fm) (hl : φ.Lin) (hf : 1 ≤ φ.fl) (hr : 1 ≤ φ.rl) (ρ : Nat → Bool) :
    ∃ σ, (∃ c, φ.restr σ = .inl c) ∨ (∃ ψ, φ.restr σ = .inr ψ ∧ ψ.leaves + 1 ≤ φ.rl) := by
  induction φ with
  | rel => simp [fl] at hf
  | fr => simp [rl] at hr
  | and a b iha ihb =>
    obtain ⟨la, lb, _⟩ := hl
    -- if a side is all-fresh, make it false: the conjunction collapses
    by_cases ra : a.rl = 0
    · obtain ⟨σ, e⟩ := allfresh_any a la ra ρ false
      refine ⟨σ, Or.inl ?_⟩
      obtain ⟨c, hc⟩ := restr_allfresh σ a ra
      have : c = false := by
        rw [← e]; exact ((restr_spec σ a).1 c hc ρ).symm
      subst this
      exact ⟨false, by simp [restr, andR, orR, hc]⟩
    by_cases rb : b.rl = 0
    · obtain ⟨σ, e⟩ := allfresh_any b lb rb ρ false
      refine ⟨σ, Or.inl ?_⟩
      obtain ⟨c, hc⟩ := restr_allfresh σ b rb
      have : c = false := by
        rw [← e]; exact ((restr_spec σ b).1 c hc ρ).symm
      subst this
      cases hA : a.restr σ with
      | inl ca => cases ca <;> exact ⟨false, by simp [restr, andR, orR, hA, hc]⟩
      | inr x => exact ⟨false, by simp [restr, andR, orR, hA, hc]⟩
    -- both sides contain relevant leaves; one side contains a fresh leaf
    have ra1 : 1 ≤ a.rl := by omega
    have rb1 : 1 ≤ b.rl := by omega
    by_cases fa : 1 ≤ a.fl
    · obtain ⟨σ, hσ⟩ := iha la fa ra1
      refine ⟨σ, ?_⟩
      have sb := (restr_spec σ b).2
      rcases hσ with ⟨c, hc⟩ | ⟨ψ, hψ, hlen⟩
      · cases c with
        | false => exact Or.inl ⟨false, by simp [restr, andR, orR, hc]⟩
        | true =>
          cases hB : b.restr σ with
          | inl cb => exact Or.inl ⟨cb, by simp [restr, andR, orR, hc, hB]⟩
          | inr y =>
            obtain ⟨_, g2, _⟩ := sb y hB
            exact Or.inr ⟨y, by simp [restr, andR, orR, hc, hB], by simp only [rl]; omega⟩
      · cases hB : b.restr σ with
        | inl cb =>
          cases cb with
          | false => exact Or.inl ⟨false, by simp [restr, andR, orR, hψ, hB]⟩
          | true => exact Or.inr ⟨ψ, by simp [restr, andR, orR, hψ, hB], by simp only [rl]; omega⟩
        | inr y =>
          obtain ⟨_, g2, _⟩ := sb y hB
          exact Or.inr ⟨and ψ y, by simp [restr, andR, orR, hψ, hB], by simp only [leaves, rl]; omega⟩
    · have fb : 1 ≤ b.fl := by simp only [fl] at hf; omega
      obtain ⟨σ, hσ⟩ := ihb lb fb rb1
      refine ⟨σ, ?_⟩
      have sa := (restr_spec σ a).2
      rcases hσ with ⟨c, hc⟩ | ⟨ψ, hψ, hlen⟩
      · cases hA : a.restr σ with
        | inl ca =>
          cases ca with
          | false => exact Or.inl ⟨false, by simp [restr, andR, orR, hA]⟩
          | true => exact Or.inl ⟨c, by simp [restr, andR, orR, hA, hc]⟩
        | inr x =>
          obtain ⟨_, g2, _⟩ := sa x hA
          cases c with
          | false => exact Or.inl ⟨false, by simp [restr, andR, orR, hA, hc]⟩
          | true => exact Or.inr ⟨x, by simp [restr, andR, orR, hA, hc], by simp only [rl]; omega⟩
      · cases hA : a.restr σ with
        | inl ca =>
          cases ca with
          | false => exact Or.inl ⟨false, by simp [restr, andR, orR, hA]⟩
          | true => exact Or.inr ⟨ψ, by simp [restr, andR, orR, hA, hψ], by simp only [rl]; omega⟩
        | inr x =>
          obtain ⟨_, g2, _⟩ := sa x hA
          exact Or.inr ⟨and x ψ, by simp [restr, andR, orR, hA, hψ], by simp only [leaves, rl]; omega⟩
  | or a b iha ihb =>
    obtain ⟨la, lb, _⟩ := hl
    by_cases ra : a.rl = 0
    · obtain ⟨σ, e⟩ := allfresh_any a la ra ρ true
      refine ⟨σ, Or.inl ?_⟩
      obtain ⟨c, hc⟩ := restr_allfresh σ a ra
      have : c = true := by
        rw [← e]; exact ((restr_spec σ a).1 c hc ρ).symm
      subst this
      exact ⟨true, by simp [restr, andR, orR, hc]⟩
    by_cases rb : b.rl = 0
    · obtain ⟨σ, e⟩ := allfresh_any b lb rb ρ true
      refine ⟨σ, Or.inl ?_⟩
      obtain ⟨c, hc⟩ := restr_allfresh σ b rb
      have : c = true := by
        rw [← e]; exact ((restr_spec σ b).1 c hc ρ).symm
      subst this
      cases hA : a.restr σ with
      | inl ca => cases ca <;> exact ⟨true, by simp [restr, andR, orR, hA, hc]⟩
      | inr x => exact ⟨true, by simp [restr, andR, orR, hA, hc]⟩
    have ra1 : 1 ≤ a.rl := by omega
    have rb1 : 1 ≤ b.rl := by omega
    by_cases fa : 1 ≤ a.fl
    · obtain ⟨σ, hσ⟩ := iha la fa ra1
      refine ⟨σ, ?_⟩
      have sb := (restr_spec σ b).2
      rcases hσ with ⟨c, hc⟩ | ⟨ψ, hψ, hlen⟩
      · cases c with
        | true => exact Or.inl ⟨true, by simp [restr, andR, orR, hc]⟩
        | false =>
          cases hB : b.restr σ with
          | inl cb => exact Or.inl ⟨cb, by simp [restr, andR, orR, hc, hB]⟩
          | inr y =>
            obtain ⟨_, g2, _⟩ := sb y hB
            exact Or.inr ⟨y, by simp [restr, andR, orR, hc, hB], by simp only [rl]; omega⟩
      · cases hB : b.restr σ with
        | inl cb =>
          cases cb with
          | true => exact Or.inl ⟨true, by simp [restr, andR, orR, hψ, hB]⟩
          | false => exact Or.inr ⟨ψ, by simp [restr, andR, orR, hψ, hB], by simp only [rl]; omega⟩
        | inr y =>
          obtain ⟨_, g2, _⟩ := sb y hB
          exact Or.inr ⟨or ψ y, by simp [restr, andR, orR, hψ, hB], by simp only [leaves, rl]; omega⟩
    · have fb : 1 ≤ b.fl := by simp only [fl] at hf; omega
      obtain ⟨σ, hσ⟩ := ihb lb fb rb1
      refine ⟨σ, ?_⟩
      have sa := (restr_spec σ a).2
      rcases hσ with ⟨c, hc⟩ | ⟨ψ, hψ, hlen⟩
      · cases hA : a.restr σ with
        | inl ca =>
          cases ca with
          | true => exact Or.inl ⟨true, by simp [restr, andR, orR, hA]⟩
          | false => exact Or.inl ⟨c, by simp [restr, andR, orR, hA, hc]⟩
        | inr x =>
          obtain ⟨_, g2, _⟩ := sa x hA
          cases c with
          | true => exact Or.inl ⟨true, by simp [restr, andR, orR, hA, hc]⟩
          | false => exact Or.inr ⟨x, by simp [restr, andR, orR, hA, hc], by simp only [rl]; omega⟩
      · cases hA : a.restr σ with
        | inl ca =>
          cases ca with
          | true => exact Or.inl ⟨true, by simp [restr, andR, orR, hA]⟩
          | false => exact Or.inr ⟨ψ, by simp [restr, andR, orR, hA, hψ], by simp only [rl]; omega⟩
        | inr x =>
          obtain ⟨_, g2, _⟩ := sa x hA
          exact Or.inr ⟨or x ψ, by simp [restr, andR, orR, hA, hψ], by simp only [leaves, rl]; omega⟩

/-- (C) all-fresh read-once formulas compute no constant -/
theorem linear_allfresh_not_const (φ : Fm) (hl : φ.Lin) (hr : φ.rl = 0) (c : Bool) :
    ¬ φ.Computes (fun _ => c) := by
  intro h
  obtain ⟨σ, e⟩ := allfresh_any φ hl hr (fun _ => false) (!c)
  have := h (fun _ => false) σ
  rw [e] at this; cases c <;> simp at this

/-- (B) the fresh-block bound: with pairwise-distinct fresh variables, one more relevant leaf goes -/
theorem fresh_block_bound (φ : Fm) (f : (Nat → Bool) → Bool)
    (hc : φ.Computes f) (hn : NonConst f) (hl : φ.Lin) (hf : 1 ≤ φ.fl) :
    ∃ ψ : Fm, ψ.RelOnly ∧ ψ.Computes f ∧ ψ.leaves + 1 ≤ φ.rl := by
  obtain ⟨ρ₁, ρ₂, hne⟩ := hn
  by_cases hr : φ.rl = 0
  · exfalso
    obtain ⟨σ, e⟩ := allfresh_any φ hl hr ρ₁ (!(f ρ₁))
    have := hc ρ₁ σ; rw [e] at this; cases h : f ρ₁ <;> simp [h] at this
  obtain ⟨σ, hσ⟩ := block_step φ hl hf (by omega) ρ₁
  rcases hσ with ⟨c, hcst⟩ | ⟨ψ, hψ, hlen⟩
  · exfalso; apply hne
    have k1 : φ.eval ρ₁ σ = c := (restr_spec σ φ).1 c hcst ρ₁
    have k2 : φ.eval ρ₂ σ = c := (restr_spec σ φ).1 c hcst ρ₂
    rw [← hc ρ₁ σ, ← hc ρ₂ σ, k1, k2]
  · obtain ⟨g1, _, g3⟩ := (restr_spec σ φ).2 ψ hψ
    have g3' : ∀ ρ, φ.eval ρ σ = ψ.eval ρ σ := fun ρ => g3 ρ
    refine ⟨ψ, g1, fun ρ τ => ?_, hlen⟩
    rw [relonly_eval ψ g1 ρ τ σ, ← g3' ρ, hc ρ σ]

/-- the tautology block: (((y₀ ∨ ¬y₀) ∨ y₁) ∨ …) ∨ y_{k}, with k + 3 leaves -/
def taut : Nat → Fm
  | 0 => or (fr 0 false) (fr 0 true)
  | k + 1 => or (taut k) (fr (k + 1) false)

theorem taut_true (k : Nat) (ρ σ : Nat → Bool) : (taut k).eval ρ σ = true := by
  induction k with
  | zero => cases h : σ 0 <;> simp [taut, eval, h]
  | succ k ih => simp [taut, eval, ih]

theorem taut_leaves (k : Nat) : (taut k).leaves = k + 2 := by
  induction k with
  | zero => rfl
  | succ k ih => simp [taut, leaves, ih]

theorem taut_fv (k : Nat) : ∀ j, j ≤ k → j ∈ (taut k).fv := by
  induction k with
  | zero => intro j hj; have : j = 0 := by omega
            subst this; simp [taut, fv]
  | succ k ih =>
    intro j hj
    simp only [taut, fv, List.mem_append]
    by_cases h : j ≤ k
    · exact Or.inl (ih j h)
    · right; have : j = k + 1 := by omega
      subst this; simp

/-- (D) lower-bound construction: ψ ∧ taut k computes what ψ computes, with k + 2 more leaves
    and fresh variables 0 … k (that is, k + 1 distinct fresh variables) -/
theorem lower_bound (ψ : Fm) (f : (Nat → Bool) → Bool) (hc : ψ.Computes f) (k : Nat) :
    (and ψ (taut k)).Computes f ∧ (and ψ (taut k)).leaves = ψ.leaves + (k + 2) ∧
    ∀ j, j ≤ k → j ∈ (and ψ (taut k)).fv := by
  refine ⟨fun ρ σ => by simp [eval, taut_true, hc ρ σ], by simp [leaves, taut_leaves], ?_⟩
  intro j hj; simp only [fv, List.mem_append]; exact Or.inr (taut_fv k j hj)

/-! ## Closing the distinct-count step -/

/-- remove duplicates (keeps the last occurrence) -/
def dedup : List Nat → List Nat
  | [] => []
  | x :: xs => if x ∈ xs then dedup xs else x :: dedup xs

/-- no duplicates -/
def nd : List Nat → Prop
  | [] => True
  | x :: xs => x ∉ xs ∧ nd xs

theorem dedup_length_le (l : List Nat) : (dedup l).length ≤ l.length := by
  induction l with
  | nil => simp [dedup]
  | cons x xs ih =>
    unfold dedup
    split
    · simp only [List.length_cons]; omega
    · simp only [List.length_cons]; omega

theorem nd_of_dedup_length (l : List Nat) (h : (dedup l).length = l.length) : nd l := by
  induction l with
  | nil => trivial
  | cons x xs ih =>
    unfold dedup at h
    split at h
    · have := dedup_length_le xs
      simp only [List.length_cons] at h; omega
    · rename_i hx
      simp only [List.length_cons] at h
      exact ⟨hx, ih (by omega)⟩

theorem nd_append (a b : List Nat) (h : nd (a ++ b)) :
    nd a ∧ nd b ∧ ∀ j, j ∈ a → j ∉ b := by
  induction a with
  | nil => exact ⟨trivial, h, fun j hj => by simp at hj⟩
  | cons x xs ih =>
    obtain ⟨hx, hrest⟩ := h
    obtain ⟨h1, h2, h3⟩ := ih hrest
    refine ⟨⟨fun hm => hx (List.mem_append_left _ hm), h1⟩, h2, fun j hj => ?_⟩
    simp only [List.mem_cons] at hj
    rcases hj with rfl | hj
    · exact fun hb => hx (List.mem_append_right _ hb)
    · exact h3 j hj

theorem lin_of_nd (φ : Fm) (h : nd φ.fv) : φ.Lin := by
  induction φ with
  | rel => trivial
  | fr => trivial
  | and a b iha ihb =>
    obtain ⟨h1, h2, h3⟩ := nd_append _ _ h
    exact ⟨iha h1, ihb h2, h3⟩
  | or a b iha ihb =>
    obtain ⟨h1, h2, h3⟩ := nd_append _ _ h
    exact ⟨iha h1, ihb h2, h3⟩

theorem fl_eq_length (φ : Fm) : φ.fl = φ.fv.length := by
  induction φ with
  | rel => rfl
  | fr => rfl
  | and a b iha ihb => simp [fl, fv, iha, ihb]
  | or a b iha ihb => simp [fl, fv, iha, ihb]

/-- number of distinct fresh variables -/
def dc (φ : Fm) : Nat := (dedup φ.fv).length

/-- **Codimension upper bound (full).** If φ computes a non-constant f and uses at least one fresh
    variable, some relevant-only ψ computes f with  leaves ψ + dc φ + 1 ≤ leaves φ.
    With L(f) ≤ leaves ψ this is  dc φ ≤ s − 1 − L(f). -/
theorem codim_upper (φ : Fm) (f : (Nat → Bool) → Bool)
    (hc : φ.Computes f) (hn : NonConst f) (hd : 1 ≤ dc φ) :
    ∃ ψ : Fm, ψ.RelOnly ∧ ψ.Computes f ∧ ψ.leaves + dc φ + 1 ≤ φ.leaves := by
  have hle : dc φ ≤ φ.fl := by rw [fl_eq_length]; exact dedup_length_le _
  have hs := leaves_eq φ
  by_cases hlt : dc φ < φ.fl
  · obtain ⟨ψ, h1, h2, h3⟩ := restriction_bound φ f hc hn
    exact ⟨ψ, h1, h2, by omega⟩
  · have heq : dc φ = φ.fl := by omega
    have hnd : nd φ.fv := nd_of_dedup_length _ (by rw [← fl_eq_length]; exact heq)
    obtain ⟨ψ, h1, h2, h3⟩ := fresh_block_bound φ f hc hn (lin_of_nd φ hnd) (by omega)
    exact ⟨ψ, h1, h2, by omega⟩

/-- **Constant case (full).** A formula computing a constant has fewer distinct fresh variables
    than leaves. -/
theorem codim_upper_const (φ : Fm) (c : Bool) (hc : φ.Computes (fun _ => c)) :
    dc φ + 1 ≤ φ.leaves := by
  have hle : dc φ ≤ φ.fl := by rw [fl_eq_length]; exact dedup_length_le _
  have hs := leaves_eq φ
  by_cases hr : φ.rl = 0
  · by_cases hlt : dc φ < φ.fl
    · omega
    · have heq : dc φ = φ.fl := by omega
      have hnd : nd φ.fv := nd_of_dedup_length _ (by rw [← fl_eq_length]; exact heq)
      exact absurd hc (linear_allfresh_not_const φ (lin_of_nd φ hnd) hr c)
  · omega

end Fm
