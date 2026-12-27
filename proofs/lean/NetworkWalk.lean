/-
  Walk lemma behind Theorem 3 of research/NETWORK_CODIMENSION.md (claim P467). Lean 4 core only.
  Check with:  lean proofs/lean/NetworkWalk.lean

  Vectors are x : Nat → Bool, read on the first m coordinates; a neuron's pre-activation is
  dot a x m = Σ_{i<m} (if x i then a i else 0).  A weight vector is *unit* if every a i ∈ {−1,0,1}.

  * `walk` (discrete intermediate values inside a half-space): if a₁ is unit, x and z both satisfy
    c ≤ dot a₂ · m, and v lies between dot a₁ x m and dot a₁ z m, then some y with c ≤ dot a₂ y m has
    dot a₁ y m = v.  (a₂ arbitrary.)  Proof: induction on the Hamming distance, flipping one differing
    coordinate at whichever end does not lower dot a₂.
  * `no_skip`: the contradiction used twice in Theorem 3's proof: inside {c ≤ dot a₂}, a unit
    pre-activation cannot pass from ≥ v to ≤ v without taking the value v.
  * `attain`: for unit a, if some x has dot ≥ t and some z has dot ≤ t − 1, both t and t − 1 are
    attained — the core of the carrier lemma.
-/

def dot (a : Nat → Int) (x : Nat → Bool) : Nat → Int
  | 0 => 0
  | k + 1 => dot a x k + (if x k then a k else 0)

def flipAt (x : Nat → Bool) (j : Nat) : Nat → Bool := fun i => if i = j then !x i else x i

/-- Hamming distance on the first m coordinates -/
def hd (x z : Nat → Bool) : Nat → Nat
  | 0 => 0
  | k + 1 => hd x z k + (if x k = z k then 0 else 1)

def UnitW (a : Nat → Int) (m : Nat) : Prop := ∀ i, i < m → -1 ≤ a i ∧ a i ≤ 1

theorem dot_congr (a : Nat → Int) (x x' : Nat → Bool) (m : Nat) (h : ∀ i, i < m → x i = x' i) :
    dot a x m = dot a x' m := by
  induction m with
  | zero => rfl
  | succ k ih =>
    simp only [dot, ih (fun i hi => h i (by omega)), h k (by omega)]

theorem dot_flip (a : Nat → Int) (x : Nat → Bool) (j m : Nat) (hj : j < m) :
    dot a (flipAt x j) m = dot a x m + (if x j then -a j else a j) := by
  induction m with
  | zero => omega
  | succ k ih =>
    by_cases hjk : j = k
    · subst hjk
      have hc : dot a (flipAt x j) j = dot a x j :=
        dot_congr a _ _ j (fun i hi => by simp [flipAt, show i ≠ j by omega])
      simp only [dot, hc, flipAt, if_pos rfl]
      cases x j <;> simp <;> omega
    · have hlt : j < k := by omega
      simp only [dot, ih hlt, flipAt, if_neg (show k ≠ j from fun h => hjk h.symm)]
      omega

theorem dot_zero (x : Nat → Bool) (m : Nat) : dot (fun _ => 0) x m = 0 := by
  induction m with
  | zero => rfl
  | succ k ih => simp [dot, ih]

theorem hd_congr (x x' z : Nat → Bool) (m : Nat) (h : ∀ i, i < m → x i = x' i) :
    hd x z m = hd x' z m := by
  induction m with
  | zero => rfl
  | succ k ih => simp only [hd, ih (fun i hi => h i (by omega)), h k (by omega)]

theorem hd_congr_r (x z z' : Nat → Bool) (m : Nat) (h : ∀ i, i < m → z i = z' i) :
    hd x z m = hd x z' m := by
  induction m with
  | zero => rfl
  | succ k ih => simp only [hd, ih (fun i hi => h i (by omega)), h k (by omega)]

theorem hd_zero_dot_eq (a : Nat → Int) (x z : Nat → Bool) (m : Nat) (h : hd x z m = 0) :
    dot a x m = dot a z m := by
  induction m with
  | zero => rfl
  | succ k ih =>
    simp only [hd] at h
    have h1 : hd x z k = 0 := by split at h <;> omega
    have h2 : x k = z k := by
      by_cases e : x k = z k
      · exact e
      · simp [e] at h
    simp only [dot, ih h1, h2]

theorem hd_pos_exists (x z : Nat → Bool) (m : Nat) (h : 0 < hd x z m) :
    ∃ j, j < m ∧ x j ≠ z j := by
  induction m with
  | zero => simp [hd] at h
  | succ k ih =>
    simp only [hd] at h
    by_cases e : x k = z k
    · simp [e] at h
      obtain ⟨j, hj, hne⟩ := ih h
      exact ⟨j, by omega, hne⟩
    · exact ⟨k, by omega, e⟩

theorem hd_flip_left (x z : Nat → Bool) (j m : Nat) (hj : j < m) (hne : x j ≠ z j) :
    hd (flipAt x j) z m + 1 = hd x z m := by
  induction m with
  | zero => omega
  | succ k ih =>
    by_cases hjk : j = k
    · subst hjk
      have hc : hd (flipAt x j) z j = hd x z j :=
        hd_congr _ _ z j (fun i hi => by simp [flipAt, show i ≠ j by omega])
      have hz : (!x j) = z j := by cases h1 : x j <;> cases h2 : z j <;> simp_all
      simp only [hd, hc, flipAt, if_pos rfl, hz, if_neg hne]
      simp
    · have hlt : j < k := by omega
      have := ih hlt
      simp only [hd, flipAt, if_neg (show k ≠ j from fun h => hjk h.symm)]
      omega

theorem hd_flip_right (x z : Nat → Bool) (j m : Nat) (hj : j < m) (hne : x j ≠ z j) :
    hd x (flipAt z j) m + 1 = hd x z m := by
  induction m with
  | zero => omega
  | succ k ih =>
    by_cases hjk : j = k
    · subst hjk
      have hc : hd x (flipAt z j) j = hd x z j :=
        hd_congr_r x _ _ j (fun i hi => by simp [flipAt, show i ≠ j by omega])
      have hz : x j = (!z j) := by cases h1 : x j <;> cases h2 : z j <;> simp_all
      simp only [hd, hc, flipAt, if_pos rfl, hz, if_neg hne]
      simp
    · have hlt : j < k := by omega
      have := ih hlt
      simp only [hd, flipAt, if_neg (show k ≠ j from fun h => hjk h.symm)]
      omega

/-- discrete intermediate values inside a half-space -/
theorem walk (a1 a2 : Nat → Int) (c : Int) (m : Nat) (hu : UnitW a1 m) :
    ∀ n, ∀ x z : Nat → Bool, hd x z m = n → c ≤ dot a2 x m → c ≤ dot a2 z m →
      ∀ v, ((dot a1 x m ≤ v ∧ v ≤ dot a1 z m) ∨ (dot a1 z m ≤ v ∧ v ≤ dot a1 x m)) →
        ∃ y, c ≤ dot a2 y m ∧ dot a1 y m = v := by
  intro n
  induction n with
  | zero =>
    intro x z hn hx hz v hv
    have := hd_zero_dot_eq a1 x z m hn
    exact ⟨x, hx, by omega⟩
  | succ n ih =>
    intro x z hn hx hz v hv
    obtain ⟨j, hj, hne⟩ := hd_pos_exists x z m (by omega)
    have hzj : z j = !x j := by cases h1 : x j <;> cases h2 : z j <;> simp_all
    have hu1 := hu j hj
    by_cases hd2 : 0 ≤ (if x j then -a2 j else a2 j)
    · -- flipAt x at j: dot a2 does not decrease
      have e2 := dot_flip a2 x j m hj
      have e1 := dot_flip a1 x j m hj
      have hn' : hd (flipAt x j) z m = n := by have := hd_flip_left x z j m hj hne; omega
      have hx' : c ≤ dot a2 (flipAt x j) m := by omega
      have hd1 : -1 ≤ (if x j then -a1 j else a1 j) ∧ (if x j then -a1 j else a1 j) ≤ 1 := by
        cases x j <;> simp <;> omega
      by_cases hin : (dot a1 (flipAt x j) m ≤ v ∧ v ≤ dot a1 z m) ∨ (dot a1 z m ≤ v ∧ v ≤ dot a1 (flipAt x j) m)
      · exact ih (flipAt x j) z hn' hx' hz v hin
      · by_cases hvx : v = dot a1 x m
        · exact ⟨x, hx, hvx.symm⟩
        · exact ⟨flipAt x j, hx', by omega⟩
    · -- flipAt z at j instead: dot a2 increases there
      have e2 := dot_flip a2 z j m hj
      have e1 := dot_flip a1 z j m hj
      have hn' : hd x (flipAt z j) m = n := by have := hd_flip_right x z j m hj hne; omega
      have hd2' : 0 ≤ (if z j then -a2 j else a2 j) := by
        rw [hzj]; cases h : x j <;> simp [h] at hd2 ⊢ <;> omega
      have hz' : c ≤ dot a2 (flipAt z j) m := by omega
      have hd1 : -1 ≤ (if z j then -a1 j else a1 j) ∧ (if z j then -a1 j else a1 j) ≤ 1 := by
        cases z j <;> simp <;> omega
      by_cases hin : (dot a1 x m ≤ v ∧ v ≤ dot a1 (flipAt z j) m) ∨ (dot a1 (flipAt z j) m ≤ v ∧ v ≤ dot a1 x m)
      · exact ih x (flipAt z j) hn' hx hz' v hin
      · by_cases hvz : v = dot a1 z m
        · exact ⟨z, hz, hvz.symm⟩
        · exact ⟨flipAt z j, hz', by omega⟩

/-- the contradiction used in Theorem 3: a unit pre-activation cannot skip a value inside a half-space -/
theorem no_skip (a1 a2 : Nat → Int) (c v : Int) (m : Nat) (hu : UnitW a1 m) (x z : Nat → Bool)
    (hx : c ≤ dot a2 x m) (hz : c ≤ dot a2 z m) (h1 : v ≤ dot a1 x m) (h2 : dot a1 z m ≤ v)
    (forbid : ∀ y, c ≤ dot a2 y m → dot a1 y m ≠ v) : False := by
  obtain ⟨y, hy, hv⟩ := walk a1 a2 c m hu _ x z rfl hx hz v (Or.inr ⟨h2, h1⟩)
  exact forbid y hy hv

/-- carrier-lemma core: a non-constant unit neuron attains both t and t − 1 -/
theorem attain (a : Nat → Int) (t : Int) (m : Nat) (hu : UnitW a m) (x z : Nat → Bool)
    (hx : t ≤ dot a x m) (hz : dot a z m ≤ t - 1) :
    (∃ y, dot a y m = t) ∧ (∃ y, dot a y m = t - 1) := by
  have h0x : (0 : Int) ≤ dot (fun _ => 0) x m := by rw [dot_zero]; omega
  have h0z : (0 : Int) ≤ dot (fun _ => 0) z m := by rw [dot_zero]; omega
  obtain ⟨y1, -, e1⟩ := walk a (fun _ => 0) 0 m hu _ x z rfl h0x h0z t (Or.inr ⟨by omega, hx⟩)
  obtain ⟨y0, -, e0⟩ := walk a (fun _ => 0) 0 m hu _ x z rfl h0x h0z (t - 1) (Or.inr ⟨hz, by omega⟩)
  exact ⟨⟨y1, e1⟩, ⟨y0, e0⟩⟩
