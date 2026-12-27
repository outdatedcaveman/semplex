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


/-! ### From dot products to the class step, and the class-by-class induction -/

def dot (b : Nat → Int) (y : Nat → Bool) : Nat → Int
  | 0 => 0
  | k + 1 => dot b y k + (if y k then b k else 0)

/-- set every coordinate of the list l to true -/
def fill (l : List Nat) (y : Nat → Bool) : Nat → Bool := fun i => if i ∈ l then true else y i

theorem dot_congr (b : Nat → Int) (y y' : Nat → Bool) (u : Nat) (h : ∀ i, i < u → y i = y' i) :
    dot b y u = dot b y' u := by
  induction u with
  | zero => rfl
  | succ k ih => simp only [dot, ih (fun i hi => h i (by omega)), h k (by omega)]

/-- turning one false coordinate k < u true adds b k -/
theorem dot_set (b : Nat → Int) (y : Nat → Bool) (k u : Nat) (hk : k < u) (hy : y k = false) :
    dot b (fun i => if i = k then true else y i) u = dot b y u + b k := by
  induction u with
  | zero => omega
  | succ n ih =>
    by_cases h : k = n
    · subst h
      have : dot b (fun i => if i = k then true else y i) k = dot b y k :=
        dot_congr b _ _ k (fun i hi => by simp [show i ≠ k by omega])
      simp only [dot]
      rw [this]
      simp [hy]
    · have := ih (by omega)
      simp only [dot, this, show (n = k) = False from propext ⟨fun e => h e.symm, False.elim⟩, if_false]
      omega

theorem fill_append (l : List Nat) (k : Nat) (y : Nat → Bool) :
    fill (l ++ [k]) y = fun i => if i = k then true else fill l y i := by
  funext i
  by_cases hi : i = k
  · subst hi; simp [fill]
  · simp [fill, hi]

/-- coordinates where b vanishes do not change b·y -/
theorem dot_fill_zero (b : Nat → Int) (l : List Nat) (y : Nat → Bool) (u : Nat) (h : ∀ k, k ∈ l → b k = 0) :
    dot b (fill l y) u = dot b y u := by
  induction u with
  | zero => rfl
  | succ n ih =>
    simp only [dot, ih]
    by_cases hn : n ∈ l
    · have := h n hn; simp [fill, hn, this]
    · simp [fill, hn]

/-- prefix fills along a class with b ≥ 1 on it: each step adds ≥ 1 -/
theorem fill_step_pos (b : Nat → Int) (C : List Nat) (y : Nat → Bool) (u c : Nat) (hc : c < C.length)
    (hnd : C.Nodup) (hu : ∀ k, k ∈ C → k < u) (hy : ∀ k, k ∈ C → y k = false) (hb : ∀ k, k ∈ C → 1 ≤ b k) :
    dot b (fill (C.take c) y) u + 1 ≤ dot b (fill (C.take (c + 1)) y) u := by
  have hmem : C[c] ∈ C := List.getElem_mem C c hc
  rw [List.take_succ, List.getElem?_eq_getElem hc]
  simp only [Option.toList]
  rw [fill_append]
  have hnot : C[c] ∉ C.take c := by
    intro hin
    have hp : List.Pairwise (· ≠ ·) (C.take c ++ C.drop c) := by rw [List.take_append_drop]; exact hnd
    have hd : C[c] ∈ C.drop c := by rw [List.drop_eq_getElem_cons hc]; exact List.mem_cons_self _ _
    exact (List.pairwise_append.mp hp).2.2 _ hin _ hd rfl
  have hfalse : fill (C.take c) y C[c] = false := by simp [fill, hnot, hy _ hmem]
  rw [dot_set b (fill (C.take c) y) C[c] u (hu _ hmem) hfalse]
  have := hb _ hmem
  omega


theorem fill_step_neg (b : Nat → Int) (C : List Nat) (y : Nat → Bool) (u c : Nat) (hc : c < C.length)
    (hnd : C.Nodup) (hu : ∀ k, k ∈ C → k < u) (hy : ∀ k, k ∈ C → y k = false) (hb : ∀ k, k ∈ C → b k ≤ -1) :
    dot b (fill (C.take (c + 1)) y) u + 1 ≤ dot b (fill (C.take c) y) u := by
  have h := fill_step_pos (fun k => - b k) C y u c hc hnd hu hy (fun k hk => by have := hb k hk; show 1 ≤ -b k; omega)
  have neg : ∀ z : Nat → Bool, ∀ n, dot (fun k => - b k) z n = - dot b z n := by
    intro z n
    induction n with
    | zero => rfl
    | succ m ih => simp only [dot, ih]; split <;> omega
  rw [neg, neg] at h
  omega

theorem cnt_congr (p q : Nat → Bool) (n : Nat) (h : ∀ c, c < n → p c = q c) : cnt p n = cnt q n := by
  induction n with
  | zero => rfl
  | succ k ih => simp only [cnt, ih (fun c hc => h c (by omega)), h k (by omega)]

def moved (b : Nat → Int) (C : List Nat) : Bool := C.any (fun k => b k != 0)

theorem not_moved (b : Nat → Int) (C : List Nat) (h : moved b C = false) : ∀ k, k ∈ C → b k = 0 := by
  intro k hk
  by_cases hb : b k = 0
  · exact hb
  · exfalso
    have : moved b C = true := List.any_eq_true.mpr ⟨k, hk, by simp [hb]⟩
    rw [this] at h; exact Bool.noConfusion h

theorem cnt_mono (p q : Nat → Bool) (h : ∀ c, p c = true → q c = true) (n : Nat) : cnt p n ≤ cnt q n := by
  induction n with
  | zero => simp [cnt]
  | succ k ih =>
    simp only [cnt]
    by_cases hp : p k = true
    · have := h k hp; simp [hp, this]; omega
    · have hp' : p k = false := by simpa using hp
      rw [hp']; simp only [Bool.false_eq_true, if_false, Nat.add_zero]; split <;> omega

/-- the window count for one neuron along the prefix fills of a sign-consistent class -/
theorem class_count (b : Nat → Int) (C : List Nat) (y : Nat → Bool) (u : Nat) (lo hi : Int) (l : Nat)
    (hnd : C.Nodup) (hu : ∀ k, k ∈ C → k < u) (hy : ∀ k, k ∈ C → y k = false)
    (hs : (∀ k, k ∈ C → b k = 0) ∨ (∀ k, k ∈ C → 1 ≤ b k) ∨ (∀ k, k ∈ C → b k ≤ -1))
    (hl : hi - lo + 1 ≤ l) :
    cnt (fun c => moved b C && decide (lo ≤ dot b (fill (C.take c) y) u ∧ dot b (fill (C.take c) y) u ≤ hi))
      (C.length + 1) ≤ l := by
  let Z : Nat → Int := fun c => dot b (fill (C.take c) y) u
  rcases hs with h0 | hpos | hneg
  · by_cases hm : moved b C = true
    · exfalso
      simp only [moved, List.any_eq_true] at hm
      obtain ⟨k, hk, hb⟩ := hm
      have := h0 k hk; simp [this] at hb
    · have hmf : moved b C = false := by simpa using hm
      have : (fun c => moved b C && decide (lo ≤ dot b (fill (C.take c) y) u ∧ dot b (fill (C.take c) y) u ≤ hi))
          = fun _ => false := by funext c; simp [hmf]
      rw [this, cnt_false]; omega
  · let zext : Nat → Int := fun c => if c ≤ C.length then Z c else Z C.length + ((c - C.length : Nat) : Int)
    have inc : ∀ c, zext c + 1 ≤ zext (c + 1) := by
      intro c
      by_cases hc : c < C.length
      · simp only [zext, show c ≤ C.length by omega, show c + 1 ≤ C.length by omega, if_true, Z]
        exact fill_step_pos b C y u c hc hnd hu hy hpos
      · by_cases he : c = C.length
        · rw [he]
          simp only [zext, if_pos (Nat.le_refl C.length), if_neg (show ¬ (C.length + 1 ≤ C.length) by omega)]
          omega
        · simp only [zext, show ¬ c ≤ C.length by omega, show ¬ (c + 1 ≤ C.length) by omega, if_false]
          omega
    have wc := window_count zext inc lo hi (C.length + 1)
    have e : cnt (fun c => moved b C && decide (lo ≤ dot b (fill (C.take c) y) u ∧ dot b (fill (C.take c) y) u ≤ hi)) (C.length + 1)
        ≤ cnt (fun c => decide (lo ≤ zext c ∧ zext c ≤ hi)) (C.length + 1) := by
      have : cnt (fun c => decide (lo ≤ zext c ∧ zext c ≤ hi)) (C.length + 1)
          = cnt (fun c => decide (lo ≤ Z c ∧ Z c ≤ hi)) (C.length + 1) :=
        cnt_congr _ _ _ (fun c hc => by simp only [zext, show c ≤ C.length by omega, if_true])
      rw [this]
      exact cnt_mono _ _ (fun c hc => by simp at hc ⊢; exact hc.2) _
    have : (cnt (fun c => decide (lo ≤ zext c ∧ zext c ≤ hi)) (C.length + 1) : Int) ≤ l := by
      have := wc; omega
    omega
  · let zext : Nat → Int := fun c => if c ≤ C.length then Z c else Z C.length - ((c - C.length : Nat) : Int)
    have dec : ∀ c, zext (c + 1) + 1 ≤ zext c := by
      intro c
      by_cases hc : c < C.length
      · simp only [zext, show c ≤ C.length by omega, show c + 1 ≤ C.length by omega, if_true, Z]
        exact fill_step_neg b C y u c hc hnd hu hy hneg
      · by_cases he : c = C.length
        · rw [he]
          simp only [zext, if_pos (Nat.le_refl C.length), if_neg (show ¬ (C.length + 1 ≤ C.length) by omega)]
          omega
        · simp only [zext, show ¬ c ≤ C.length by omega, show ¬ (c + 1 ≤ C.length) by omega, if_false]
          omega
    have wc := window_count_dec zext dec lo hi (C.length + 1)
    have e : cnt (fun c => moved b C && decide (lo ≤ dot b (fill (C.take c) y) u ∧ dot b (fill (C.take c) y) u ≤ hi)) (C.length + 1)
        ≤ cnt (fun c => decide (lo ≤ zext c ∧ zext c ≤ hi)) (C.length + 1) := by
      have : cnt (fun c => decide (lo ≤ zext c ∧ zext c ≤ hi)) (C.length + 1)
          = cnt (fun c => decide (lo ≤ Z c ∧ Z c ≤ hi)) (C.length + 1) :=
        cnt_congr _ _ _ (fun c hc => by simp only [zext, show c ≤ C.length by omega, if_true])
      rw [this]
      exact cnt_mono _ _ (fun c hc => by simp at hc ⊢; exact hc.2) _
    have : (cnt (fun c => decide (lo ≤ zext c ∧ zext c ≤ hi)) (C.length + 1) : Int) ≤ l := by
      have := wc; omega
    omega


def SignOK (b : Nat → Int) (C : List Nat) : Prop :=
  (∀ k, k ∈ C → b k = 0) ∨ (∀ k, k ∈ C → 1 ≤ b k) ∨ (∀ k, k ∈ C → b k ≤ -1)

/-- one class step: some prefix fill of the class puts every neuron it moves outside its window -/
theorem class_step (b : Nat → Nat → Int) (lo hi : Nat → Int) (l u : Nat) (Js C : List Nat) (y : Nat → Bool)
    (hnd : C.Nodup) (hu : ∀ k, k ∈ C → k < u) (hy : ∀ k, k ∈ C → y k = false)
    (hs : ∀ j, j ∈ Js → SignOK (b j) C) (hl : ∀ j, j ∈ Js → hi j - lo j + 1 ≤ l)
    (hn : Js.length * l < C.length + 1) :
    ∃ c, c < C.length + 1 ∧ ∀ j, j ∈ Js → moved (b j) C = true →
      ¬ (lo j ≤ dot (b j) (fill (C.take c) y) u ∧ dot (b j) (fill (C.take c) y) u ≤ hi j) := by
  let P : Nat → Nat → Bool := fun j c =>
    moved (b j) C && decide (lo j ≤ dot (b j) (fill (C.take c) y) u ∧ dot (b j) (fill (C.take c) y) u ≤ hi j)
  have hc : ∀ p, p ∈ Js.map P → cnt p (C.length + 1) ≤ l := by
    intro p hp
    obtain ⟨j, hj, rfl⟩ := List.mem_map.mp hp
    exact class_count (b j) C y u (lo j) (hi j) l hnd hu hy (hs j hj) (hl j hj)
  obtain ⟨c, hcn, hf⟩ := freeze_step (Js.map P) l (C.length + 1) hc (by rw [List.length_map]; exact hn)
  refine ⟨c, hcn, fun j hj hm hin => ?_⟩
  have := hf (P j) (List.mem_map.mpr ⟨j, hj, rfl⟩)
  simp only [P, hm, Bool.true_and, decide_eq_false_iff_not] at this
  exact this hin

/-- class-by-class freezing: if every neuron is moved by some class, one assignment puts all outside -/
theorem freeze_all (b : Nat → Nat → Int) (lo hi : Nat → Int) (l u : Nat) (Js : List Nat)
    (hl : ∀ j, j ∈ Js → hi j - lo j + 1 ≤ l) :
    ∀ (R : List (List Nat)) (y : Nat → Bool),
      (∀ C, C ∈ R → C.Nodup) → (∀ C, C ∈ R → ∀ k, k ∈ C → k < u) →
      R.Pairwise (fun C₁ C₂ => ∀ k, k ∈ C₁ → k ∉ C₂) →
      (∀ C, C ∈ R → ∀ j, j ∈ Js → SignOK (b j) C) → (∀ C, C ∈ R → Js.length * l < C.length + 1) →
      (∀ C, C ∈ R → ∀ k, k ∈ C → y k = false) →
      (∀ j, j ∈ Js → (∃ C, C ∈ R ∧ moved (b j) C = true) ∨ ¬ (lo j ≤ dot (b j) y u ∧ dot (b j) y u ≤ hi j)) →
      ∃ y', ∀ j, j ∈ Js → ¬ (lo j ≤ dot (b j) y' u ∧ dot (b j) y' u ≤ hi j) := by
  intro R
  induction R with
  | nil =>
    intro y _ _ _ _ _ _ hj
    refine ⟨y, fun j hjs => ?_⟩
    rcases hj j hjs with ⟨C, hC, _⟩ | h
    · cases hC
    · exact h
  | cons C R' ih =>
    intro y hnd hu hpw hs hsz hy hj
    obtain ⟨c, _, hc⟩ := class_step b lo hi l u Js C y (hnd C (List.mem_cons_self _ _)) (hu C (List.mem_cons_self _ _))
      (hy C (List.mem_cons_self _ _)) (hs C (List.mem_cons_self _ _)) hl (hsz C (List.mem_cons_self _ _))
    have hpw' := List.pairwise_cons.mp hpw
    apply ih (fill (C.take c) y)
      (fun C' h => hnd C' (List.mem_cons_of_mem _ h)) (fun C' h => hu C' (List.mem_cons_of_mem _ h)) hpw'.2
      (fun C' h => hs C' (List.mem_cons_of_mem _ h)) (fun C' h => hsz C' (List.mem_cons_of_mem _ h))
    · intro C' hC' k hk
      have hkC : k ∉ C := fun h => hpw'.1 C' hC' k h hk
      have hkt : k ∉ C.take c := fun h => hkC (List.mem_of_mem_take h)
      simp only [fill, hkt, if_false]
      exact hy C' (List.mem_cons_of_mem _ hC') k hk
    · intro j hjs
      by_cases hm : moved (b j) C = true
      · right; exact hc j hjs hm
      · have hmf : moved (b j) C = false := by simpa using hm
        rcases hj j hjs with ⟨C'', hC'', hm''⟩ | hout
        · rcases List.mem_cons.mp hC'' with rfl | h'
          · rw [hmf] at hm''; exact absurd hm'' (by simp)
          · left; exact ⟨C'', h', hm''⟩
        · right
          have hz := not_moved (b j) C hmf
          rw [dot_fill_zero (b j) (C.take c) y u (fun k hk => hz k (List.mem_of_mem_take hk))]
          exact hout

/-- the deterministic freezing lemma (given the sign classes): start from y = 0 -/
theorem freezing (b : Nat → Nat → Int) (lo hi : Nat → Int) (l u : Nat) (Js : List Nat) (classes : List (List Nat))
    (hl : ∀ j, j ∈ Js → hi j - lo j + 1 ≤ l)
    (hnd : ∀ C, C ∈ classes → C.Nodup) (hu : ∀ C, C ∈ classes → ∀ k, k ∈ C → k < u)
    (hpw : classes.Pairwise (fun C₁ C₂ => ∀ k, k ∈ C₁ → k ∉ C₂))
    (hs : ∀ C, C ∈ classes → ∀ j, j ∈ Js → SignOK (b j) C)
    (hsz : ∀ C, C ∈ classes → Js.length * l < C.length + 1)
    (hdes : ∀ j, j ∈ Js → ∃ C, C ∈ classes ∧ moved (b j) C = true) :
    ∃ y, ∀ j, j ∈ Js → ¬ (lo j ≤ dot (b j) y u ∧ dot (b j) y u ≤ hi j) :=
  freeze_all b lo hi l u Js hl classes (fun _ => false) hnd hu hpw hs hsz (fun _ _ _ _ => rfl)
    (fun j hj => Or.inl (hdes j hj))


/-! ### The sign classes: recursive splitting and pigeonhole -/

/-- split a coordinate list by the signs of neurons js, one neuron at a time -/
def split (b : Nat → Nat → Int) : List Nat → List Nat → List (List Nat)
  | [], K => [K]
  | j :: js, K => split b js (K.filter (fun k => decide (1 ≤ b j k))) ++
                  split b js (K.filter (fun k => decide (b j k = 0))) ++
                  split b js (K.filter (fun k => decide (b j k ≤ -1)))

theorem mem_split_sub (b : Nat → Nat → Int) : ∀ (js K : List Nat) (C : List Nat), C ∈ split b js K →
    ∀ k, k ∈ C → k ∈ K := by
  intro js
  induction js with
  | nil => intro K C hC k hk; simp [split] at hC; subst hC; exact hk
  | cons j js ih =>
    intro K C hC k hk
    simp only [split, List.mem_append] at hC
    rcases hC with (h | h) | h <;> exact (List.mem_filter.mp (ih _ C h k hk)).1

theorem split_nodup (b : Nat → Nat → Int) : ∀ (js K : List Nat), K.Nodup → ∀ C, C ∈ split b js K → C.Nodup := by
  intro js
  induction js with
  | nil => intro K hK C hC; simp [split] at hC; subst hC; exact hK
  | cons j js ih =>
    intro K hK C hC
    simp only [split, List.mem_append] at hC
    rcases hC with (h | h) | h <;> exact ih _ (hK.filter _) C h

theorem split_sign (b : Nat → Nat → Int) : ∀ (js K : List Nat) (C : List Nat), C ∈ split b js K →
    ∀ j, j ∈ js → SignOK (b j) C := by
  intro js
  induction js with
  | nil => intro K C _ j hj; cases hj
  | cons j js ih =>
    intro K C hC i hi
    simp only [split, List.mem_append] at hC
    rcases List.mem_cons.mp hi with rfl | hi'
    · rcases hC with (h | h) | h
      · right; left; intro k hk; have := (List.mem_filter.mp (mem_split_sub b js _ C h k hk)).2; simpa using this
      · left; intro k hk; have := (List.mem_filter.mp (mem_split_sub b js _ C h k hk)).2; simpa using this
      · right; right; intro k hk; have := (List.mem_filter.mp (mem_split_sub b js _ C h k hk)).2; simpa using this
    · rcases hC with (h | h) | h <;> exact ih _ C h i hi'

theorem split_disjoint (b : Nat → Nat → Int) : ∀ (js K : List Nat), K.Nodup →
    (split b js K).Pairwise (fun C₁ C₂ => ∀ k, k ∈ C₁ → k ∉ C₂) := by
  intro js
  induction js with
  | nil => intro K _; simp [split]
  | cons j js ih =>
    intro K hK
    simp only [split]
    have sub := mem_split_sub b js
    rw [List.pairwise_append, List.pairwise_append]
    refine ⟨⟨ih _ (hK.filter _), ih _ (hK.filter _), ?_⟩, ih _ (hK.filter _), ?_⟩
    · intro C₁ h₁ C₂ h₂ k hk1 hk2
      have a := (List.mem_filter.mp (sub _ C₁ h₁ k hk1)).2
      have c := (List.mem_filter.mp (sub _ C₂ h₂ k hk2)).2
      simp at a c; omega
    · intro C₁ h₁ C₂ h₂ k hk1 hk2
      have c := (List.mem_filter.mp (sub _ C₂ h₂ k hk2)).2
      rcases List.mem_append.mp h₁ with h | h
      · have a := (List.mem_filter.mp (sub _ C₁ h k hk1)).2; simp at a c; omega
      · have a := (List.mem_filter.mp (sub _ C₁ h k hk1)).2; simp at a c; omega

theorem split_length (b : Nat → Nat → Int) : ∀ (js K : List Nat), (split b js K).length ≤ 3 ^ js.length := by
  intro js
  induction js with
  | nil => intro K; simp [split]
  | cons j js ih =>
    intro K
    simp only [split, List.length_append, List.length_cons, Nat.pow_succ]
    have := ih (K.filter (fun k => decide (1 ≤ b j k)))
    have := ih (K.filter (fun k => decide (b j k = 0)))
    have := ih (K.filter (fun k => decide (b j k ≤ -1)))
    omega


theorem len_filter3 (b : Nat → Int) (q : Nat → Bool) : ∀ K : List Nat,
    (K.filter q).length = ((K.filter (fun k => decide (1 ≤ b k))).filter q).length +
      ((K.filter (fun k => decide (b k = 0))).filter q).length +
      ((K.filter (fun k => decide (b k ≤ -1))).filter q).length := by
  intro K
  induction K with
  | nil => rfl
  | cons k K ih =>
    by_cases h1 : 1 ≤ b k
    · have h2 : ¬ b k = 0 := by omega
      have h3 : ¬ b k ≤ -1 := by omega
      by_cases hq : q k = true <;> simp [List.filter_cons, h1, h2, h3, hq, ih] <;> omega
    · by_cases h2 : b k = 0
      · have h3 : ¬ b k ≤ -1 := by omega
        by_cases hq : q k = true <;> simp [List.filter_cons, h1, h2, h3, hq, ih] <;> omega
      · have h3 : b k ≤ -1 := by omega
        by_cases hq : q k = true <;> simp [List.filter_cons, h1, h2, h3, hq, ih] <;> omega

theorem filter_true (K : List Nat) : K.filter (fun _ => true) = K := by
  induction K with
  | nil => rfl
  | cons k K ih => simp [List.filter_cons, ih]

/-- pigeonhole: some class of the split carries a 3^{-|js|} share of K -/
theorem pigeon (b : Nat → Nat → Int) : ∀ (js K : List Nat), ∃ C, C ∈ split b js K ∧ K.length ≤ 3 ^ js.length * C.length := by
  intro js
  induction js with
  | nil => intro K; exact ⟨K, by simp [split], by simp⟩
  | cons j js ih =>
    intro K
    have e := len_filter3 (b j) (fun _ => true) K
    simp only [filter_true] at e
    obtain ⟨C1, h1, l1⟩ := ih (K.filter (fun k => decide (1 ≤ b j k)))
    obtain ⟨C2, h2, l2⟩ := ih (K.filter (fun k => decide (b j k = 0)))
    obtain ⟨C3, h3, l3⟩ := ih (K.filter (fun k => decide (b j k ≤ -1)))
    simp only [List.length_cons, Nat.pow_succ]
    by_cases a : C2.length ≤ C1.length ∧ C3.length ≤ C1.length
    · exact ⟨C1, by simp [split, h1], by
        have : 3 ^ js.length * C2.length ≤ 3 ^ js.length * C1.length := Nat.mul_le_mul_left _ a.1
        have : 3 ^ js.length * C3.length ≤ 3 ^ js.length * C1.length := Nat.mul_le_mul_left _ a.2
        rw [Nat.mul_comm (3 ^ js.length) 3, Nat.mul_assoc]; omega⟩
    · by_cases a2 : C3.length ≤ C2.length
      · have a1 : C1.length ≤ C2.length := by omega
        exact ⟨C2, by simp [split, h2], by
          have : 3 ^ js.length * C1.length ≤ 3 ^ js.length * C2.length := Nat.mul_le_mul_left _ a1
          have : 3 ^ js.length * C3.length ≤ 3 ^ js.length * C2.length := Nat.mul_le_mul_left _ a2
          rw [Nat.mul_comm (3 ^ js.length) 3, Nat.mul_assoc]; omega⟩
      · have a1 : C1.length ≤ C3.length := by omega
        have a2' : C2.length ≤ C3.length := by omega
        exact ⟨C3, by simp [split, h3], by
          have : 3 ^ js.length * C1.length ≤ 3 ^ js.length * C3.length := Nat.mul_le_mul_left _ a1
          have : 3 ^ js.length * C2.length ≤ 3 ^ js.length * C3.length := Nat.mul_le_mul_left _ a2'
          rw [Nat.mul_comm (3 ^ js.length) 3, Nat.mul_assoc]; omega⟩

def supp (b : Nat → Int) (K : List Nat) : Nat := (K.filter (fun k => decide (b k ≠ 0))).length

/-- every neuron of js with non-empty support has a class it moves, carrying a 3^{-|js|} share of its support -/
theorem designated (b : Nat → Nat → Int) : ∀ (js K : List Nat) (i : Nat), i ∈ js → 0 < supp (b i) K →
    ∃ C, C ∈ split b js K ∧ moved (b i) C = true ∧ supp (b i) K ≤ 3 ^ js.length * C.length := by
  intro js
  induction js with
  | nil => intro K i hi; cases hi
  | cons j js ih =>
    intro K i hi hs
    have e := len_filter3 (b j) (fun k => decide (b i k ≠ 0)) K
    simp only [List.length_cons, Nat.pow_succ]
    by_cases hij : i = j
    · subst hij
      -- the support of i is K⁺ ∪ K⁻
      have s0 : ((K.filter (fun k => decide (b i k = 0))).filter (fun k => decide (b i k ≠ 0))).length = 0 := by
        rw [List.length_eq_zero, List.filter_eq_nil]; intro k hk; have := (List.mem_filter.mp hk).2; simp at this ⊢; exact this
      have sp : ((K.filter (fun k => decide (1 ≤ b i k))).filter (fun k => decide (b i k ≠ 0))) = K.filter (fun k => decide (1 ≤ b i k)) := by
        rw [List.filter_eq_self]; intro k hk; have := (List.mem_filter.mp hk).2; simp at this ⊢; omega
      have sn : ((K.filter (fun k => decide (b i k ≤ -1))).filter (fun k => decide (b i k ≠ 0))) = K.filter (fun k => decide (b i k ≤ -1)) := by
        rw [List.filter_eq_self]; intro k hk; have := (List.mem_filter.mp hk).2; simp at this ⊢; omega
      rw [s0, sp, sn] at e
      unfold supp at hs ⊢
      by_cases big : (K.filter (fun k => decide (b i k ≤ -1))).length ≤ (K.filter (fun k => decide (1 ≤ b i k))).length
      · obtain ⟨C, hC, hl⟩ := pigeon b js (K.filter (fun k => decide (1 ≤ b i k)))
        have hne : 0 < C.length := Nat.pos_of_ne_zero (fun h0 => by rw [h0, Nat.mul_zero] at hl; omega)
        obtain ⟨k, hk⟩ : ∃ k, k ∈ C := by
          cases C with | nil => simp at hne | cons k _ => exact ⟨k, List.mem_cons_self _ _⟩
        have hb := (List.mem_filter.mp (mem_split_sub b js _ C hC k hk)).2
        refine ⟨C, by simp [split, hC], List.any_eq_true.mpr ⟨k, hk, by simp at hb ⊢; omega⟩, ?_⟩
        rw [Nat.mul_comm (3 ^ js.length) 3, Nat.mul_assoc]; omega
      · obtain ⟨C, hC, hl⟩ := pigeon b js (K.filter (fun k => decide (b i k ≤ -1)))
        have hne : 0 < C.length := Nat.pos_of_ne_zero (fun h0 => by rw [h0, Nat.mul_zero] at hl; omega)
        obtain ⟨k, hk⟩ : ∃ k, k ∈ C := by
          cases C with | nil => simp at hne | cons k _ => exact ⟨k, List.mem_cons_self _ _⟩
        have hb := (List.mem_filter.mp (mem_split_sub b js _ C hC k hk)).2
        refine ⟨C, by simp [split, hC], List.any_eq_true.mpr ⟨k, hk, by simp at hb ⊢; omega⟩, ?_⟩
        rw [Nat.mul_comm (3 ^ js.length) 3, Nat.mul_assoc]; omega
    · have hi' : i ∈ js := by rcases List.mem_cons.mp hi with h | h; exact absurd h hij; exact h
      unfold supp at hs ⊢
      -- one of the three parts carries a third of i's support
      by_cases a : ((K.filter (fun k => decide (b j k = 0))).filter (fun k => decide (b i k ≠ 0))).length ≤
            ((K.filter (fun k => decide (1 ≤ b j k))).filter (fun k => decide (b i k ≠ 0))).length ∧
          ((K.filter (fun k => decide (b j k ≤ -1))).filter (fun k => decide (b i k ≠ 0))).length ≤
            ((K.filter (fun k => decide (1 ≤ b j k))).filter (fun k => decide (b i k ≠ 0))).length
      · obtain ⟨C, hC, hm, hl⟩ := ih (K.filter (fun k => decide (1 ≤ b j k))) i hi' (by unfold supp; omega)
        unfold supp at hl
        exact ⟨C, by simp [split, hC], hm, by rw [Nat.mul_comm (3 ^ js.length) 3, Nat.mul_assoc]; omega⟩
      · by_cases a2 : ((K.filter (fun k => decide (b j k ≤ -1))).filter (fun k => decide (b i k ≠ 0))).length ≤
            ((K.filter (fun k => decide (b j k = 0))).filter (fun k => decide (b i k ≠ 0))).length
        · obtain ⟨C, hC, hm, hl⟩ := ih (K.filter (fun k => decide (b j k = 0))) i hi' (by unfold supp; omega)
          unfold supp at hl
          exact ⟨C, by simp [split, hC], hm, by rw [Nat.mul_comm (3 ^ js.length) 3, Nat.mul_assoc]; omega⟩
        · obtain ⟨C, hC, hm, hl⟩ := ih (K.filter (fun k => decide (b j k ≤ -1))) i hi' (by unfold supp; omega)
          unfold supp at hl
          exact ⟨C, by simp [split, hC], hm, by rw [Nat.mul_comm (3 ^ js.length) 3, Nat.mul_assoc]; omega⟩


/-- **Deterministic freezing lemma, from support sizes.** If each of the L neurons in Js has at least
    3^L·(L·ℓ + 1) non-zero inert weights among the coordinates 0..u−1, and every window has ≤ ℓ integers,
    then one inert assignment y puts every b_j·y outside its window. -/
theorem freezing_from_support (b : Nat → Nat → Int) (lo hi : Nat → Int) (l u : Nat) (Js : List Nat)
    (hl : ∀ j, j ∈ Js → hi j - lo j + 1 ≤ l)
    (hs : ∀ j, j ∈ Js → 3 ^ Js.length * (Js.length * l + 1) ≤ supp (b j) (List.range u)) :
    ∃ y, ∀ j, j ∈ Js → ¬ (lo j ≤ dot (b j) y u ∧ dot (b j) y u ≤ hi j) := by
  let S := split b Js (List.range u)
  let classes := S.filter (fun C => decide (Js.length * l < C.length))
  have hsub : ∀ C, C ∈ classes → C ∈ S := fun C h => (List.mem_filter.mp h).1
  apply freezing b lo hi l u Js classes hl
  · intro C hC; exact split_nodup b Js _ (List.nodup_range u) C (hsub C hC)
  · intro C hC k hk; exact List.mem_range.mp (mem_split_sub b Js _ C (hsub C hC) k hk)
  · exact List.Pairwise.sublist (List.filter_sublist _) (split_disjoint b Js _ (List.nodup_range u))
  · intro C hC; exact split_sign b Js _ C (hsub C hC)
  · intro C hC; have := (List.mem_filter.mp hC).2; simp at this; omega
  · intro j hj
    have hpos : 0 < 3 ^ Js.length := Nat.pos_pow_of_pos _ (by decide)
    have h1 := hs j hj
    have hsp : 0 < supp (b j) (List.range u) := by
      have : 0 < 3 ^ Js.length * (Js.length * l + 1) := Nat.mul_pos hpos (by omega)
      omega
    obtain ⟨C, hC, hm, hle⟩ := designated b Js (List.range u) j hj hsp
    have : Js.length * l + 1 ≤ C.length := Nat.le_of_mul_le_mul_left (Nat.le_trans h1 hle) hpos
    exact ⟨C, List.mem_filter.mpr ⟨hC, by simp; omega⟩, hm⟩

end Freeze
