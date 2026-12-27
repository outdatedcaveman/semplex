/-
  Core of the deterministic freezing lemma (Theorem 6, research/NETWORK_CODIMENSION.md). Lean 4 core only.
  Check with:  lean proofs/lean/Freezing.lean

  Filling a sign class of inert coordinates one at a time moves every affected neuron's pre-activation
  monotonically in integer steps of size ≥ 1.  Then:
  * `window_count`     : a sequence with z(c+1) ≥ z(c) + 1 lies in [lo, hi] at most hi − lo + 1 times (c < n);
  * `window_count_dec` : the same for z(c+1) ≤ z(c) − 1;
  * `union_count`      : predicates each true at ≤ ℓ steps are jointly (∨) true at ≤ L·ℓ steps;
  * `freeze_step`      : if L·ℓ < n, some step c < n makes every predicate false (every neuron outside its window).
-/
namespace Freeze

/-- number of c < n satisfying p -/
def cnt (p : Nat → Bool) : Nat → Nat
  | 0 => 0
  | n + 1 => cnt p n + (if p n then 1 else 0)

theorem grow (z : Nat → Int) (hz : ∀ c, z c + 1 ≤ z (c + 1)) : ∀ c d, z c + d ≤ z (c + d) := by
  intro c d
  induction d with
  | zero => simp
  | succ e ih =>
    have := hz (c + e)
    rw [show c + (e + 1) = c + e + 1 by omega]
    push_cast; omega

theorem window_count (z : Nat → Int) (hz : ∀ c, z c + 1 ≤ z (c + 1)) (lo hi : Int) (n : Nat) :
    (cnt (fun c => decide (lo ≤ z c ∧ z c ≤ hi)) n : Int) ≤ max 0 (hi - lo + 1) := by
  have g := grow z hz
  -- invariant: no hit yet, or some hit c with lo + (#hits − 1) ≤ z c
  have inv : ∀ n, cnt (fun c => decide (lo ≤ z c ∧ z c ≤ hi)) n = 0 ∨
      ∃ c, c < n ∧ lo ≤ z c ∧ z c ≤ hi ∧ lo + (cnt (fun c => decide (lo ≤ z c ∧ z c ≤ hi)) n : Int) - 1 ≤ z c := by
    intro n
    induction n with
    | zero => left; rfl
    | succ k ih =>
      simp only [cnt]
      by_cases hk : lo ≤ z k ∧ z k ≤ hi
      · right
        refine ⟨k, by omega, hk.1, hk.2, ?_⟩
        have hd : decide (lo ≤ z k ∧ z k ≤ hi) = true := by simp [hk]
        simp only [hd, if_true]
        rcases ih with h0 | ⟨c, hc, -, -, hcz⟩
        · rw [h0]; push_cast; omega
        · have := g c (k - c)
          rw [show c + (k - c) = k by omega] at this
          push_cast at hcz ⊢
          have : ((k - c : Nat) : Int) ≥ 1 := by omega
          omega
      · have hf : decide (lo ≤ z k ∧ z k ≤ hi) = false := by simp [hk]
        simp only [hf]
        rcases ih with h0 | ⟨c, hc, h1, h2, h3⟩
        · left; rw [h0]; rfl
        · right; exact ⟨c, by omega, h1, h2, by simpa using h3⟩
  rcases inv n with h0 | ⟨c, -, h1, h2, h3⟩
  · rw [h0]; omega
  · omega

theorem window_count_dec (z : Nat → Int) (hz : ∀ c, z (c + 1) + 1 ≤ z c) (lo hi : Int) (n : Nat) :
    (cnt (fun c => decide (lo ≤ z c ∧ z c ≤ hi)) n : Int) ≤ max 0 (hi - lo + 1) := by
  have h := window_count (fun c => - z c) (fun c => by show -z c + 1 ≤ -z (c + 1); have := hz c; omega) (-hi) (-lo) n
  have e : (fun c => decide (-hi ≤ -z c ∧ -z c ≤ -lo)) = (fun c => decide (lo ≤ z c ∧ z c ≤ hi)) := by
    funext c; apply decide_eq_decide.mpr; constructor <;> intro ⟨a, b⟩ <;> constructor <;> omega
  rw [e] at h
  omega

theorem cnt_or (p q : Nat → Bool) (n : Nat) : cnt (fun c => p c || q c) n ≤ cnt p n + cnt q n := by
  induction n with
  | zero => simp [cnt]
  | succ k ih =>
    simp only [cnt]
    by_cases hp : p k = true <;> by_cases hq : q k = true <;> simp [hp, hq] <;> omega

/-- any of a list of predicates -/
def anyP : List (Nat → Bool) → Nat → Bool
  | [], _ => false
  | p :: ps, c => p c || anyP ps c

theorem cnt_false (n : Nat) : cnt (fun _ => false) n = 0 := by
  induction n with
  | zero => rfl
  | succ k ih => simp [cnt, ih]

theorem union_count (ps : List (Nat → Bool)) (l n : Nat) (h : ∀ p, p ∈ ps → cnt p n ≤ l) :
    cnt (anyP ps) n ≤ ps.length * l := by
  induction ps with
  | nil =>
    have : anyP [] = fun _ => false := by funext c; rfl
    rw [this, cnt_false]; simp
  | cons p ps ih =>
    have e : anyP (p :: ps) = fun c => p c || anyP ps c := by funext c; rfl
    rw [e]
    have h1 := cnt_or p (anyP ps) n
    have h2 := h p (List.mem_cons_self p ps)
    have h3 := ih (fun q hq => h q (List.mem_cons_of_mem p hq))
    simp only [List.length_cons]
    rw [Nat.succ_mul]
    omega

theorem exists_false (q : Nat → Bool) : ∀ n, cnt q n < n → ∃ c, c < n ∧ q c = false := by
  intro n
  induction n with
  | zero => intro h; omega
  | succ k ih =>
    intro h
    simp only [cnt] at h
    by_cases hq : q k = true
    · simp [hq] at h
      obtain ⟨c, hc, hqc⟩ := ih (by omega)
      exact ⟨c, by omega, hqc⟩
    · exact ⟨k, by omega, by simpa using hq⟩

theorem anyP_false (ps : List (Nat → Bool)) (c : Nat) (h : anyP ps c = false) : ∀ p, p ∈ ps → p c = false := by
  induction ps with
  | nil => intro p hp; cases hp
  | cons q qs ih =>
    intro p hp
    have e : anyP (q :: qs) c = (q c || anyP qs c) := rfl
    rw [e] at h
    simp only [Bool.or_eq_false_iff] at h
    rcases List.mem_cons.mp hp with rfl | hp'
    · exact h.1
    · exact ih h.2 p hp'

/-- one class step: with more than L·ℓ positions, one position is good for every neuron -/
theorem freeze_step (ps : List (Nat → Bool)) (l n : Nat) (h : ∀ p, p ∈ ps → cnt p n ≤ l)
    (hn : ps.length * l < n) : ∃ c, c < n ∧ ∀ p, p ∈ ps → p c = false := by
  have hu := union_count ps l n h
  obtain ⟨c, hc, hf⟩ := exists_false (anyP ps) n (by omega)
  exact ⟨c, hc, anyP_false ps c hf⟩

end Freeze
