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

/-! ### Theorem 3 (AND case), end to end

  Two hidden neurons gᵢ(x, y) = [tᵢ ≤ aᵢ·x + bᵢ·y] with all weights in {−1, 0, 1}, combined by AND,
  compute f(x) for every inert y.  If f is not computed by either neuron alone (relevance), every
  inert weight is zero.  (OR and negated gates reduce to this case by complementation.) -/

def ind (k : Nat) : Nat → Bool := fun i => decide (i = k)

theorem dot_false (b : Nat → Int) (u : Nat) : dot b (fun _ => false) u = 0 := by
  induction u with
  | zero => rfl
  | succ n ih => simp [dot, ih]

theorem dot_ind (b : Nat → Int) (k u : Nat) (hk : k < u) : dot b (ind k) u = b k := by
  induction u with
  | zero => omega
  | succ n ih =>
    by_cases h : k = n
    · subst h
      have : dot b (ind k) k = 0 := by
        rw [dot_congr b (ind k) (fun _ => false) k (fun i hi => by simp [ind]; omega)]
        exact dot_false b k
      simp [dot, this, ind]
    · have := ih (by omega)
      simp [dot, this, ind, show n ≠ k from fun e => h e.symm]

/-- no negative inert weight on neuron 1 -/
theorem no_neg (a1 b1 a2 b2 : Nat → Int) (t1 t2 : Int) (m u k : Nat) (hk : k < u)
    (hu1 : UnitW a1 m) (f : (Nat → Bool) → Bool)
    (hf : ∀ x y, (t1 ≤ dot a1 x m + dot b1 y u ∧ t2 ≤ dot a2 x m + dot b2 y u) ↔ f x = true)
    (x0 : Nat → Bool) (hx0 : f x0 = true)
    (z : Nat → Bool) (hz : f z = false) (hz2 : t2 ≤ dot a2 z m) :
    b1 k ≠ -1 := by
  intro hneg
  have e1 := dot_ind b1 k u hk
  have f0 := dot_false b1 u
  have g0 := dot_false b2 u
  -- points of P satisfy a1·x ≥ t1 + 1 (use y = e_k)
  have hP : ∀ x, f x = true → t1 + 1 ≤ dot a1 x m := by
    intro x hx
    have := ((hf x (ind k)).2 hx).1
    omega
  -- z: a1·z < t1
  have hz1 : dot a1 z m < t1 := by
    by_cases hc : dot a1 z m < t1
    · exact hc
    · exfalso
      have := (hf z (fun _ => false)).1 ⟨by omega, by omega⟩
      rw [hz] at this; exact Bool.noConfusion this
  have hx0b := (hf x0 (fun _ => false)).2 hx0
  apply no_skip a1 a2 t2 t1 m hu1 x0 z (by omega) hz2 (by have := hP x0 hx0; omega) (by omega)
  intro y hy heq
  have hfy := (hf y (fun _ => false)).1 ⟨by omega, by omega⟩
  have := hP y hfy
  omega

/-- no positive inert weight on neuron 1, given that neuron 2 has none negative at k -/
theorem no_pos (a1 b1 a2 b2 : Nat → Int) (t1 t2 : Int) (m u k : Nat) (hk : k < u)
    (hu1 : UnitW a1 m) (hb2 : 0 ≤ b2 k) (f : (Nat → Bool) → Bool)
    (hf : ∀ x y, (t1 ≤ dot a1 x m + dot b1 y u ∧ t2 ≤ dot a2 x m + dot b2 y u) ↔ f x = true)
    (x0 : Nat → Bool) (hx0 : f x0 = true)
    (z : Nat → Bool) (hz : f z = false) (hz2 : t2 ≤ dot a2 z m) :
    b1 k ≠ 1 := by
  intro hpos
  have e1 := dot_ind b1 k u hk
  have e2 := dot_ind b2 k u hk
  have f0 := dot_false b1 u
  have g0 := dot_false b2 u
  -- forbidden: a1·x = t1 − 1 with a2·x + b2k ≥ t2
  have forbid : ∀ x, t2 - b2 k ≤ dot a2 x m → dot a1 x m ≠ t1 - 1 := by
    intro x hx heq
    have h1 := (hf x (ind k)).1 ⟨by omega, by omega⟩
    have h2 := ((hf x (fun _ => false)).2 h1).1
    omega
  have hz1 : dot a1 z m < t1 := by
    by_cases hc : dot a1 z m < t1
    · exact hc
    · exfalso
      have := (hf z (fun _ => false)).1 ⟨by omega, by omega⟩
      rw [hz] at this; exact Bool.noConfusion this
  have hz1' : dot a1 z m ≤ t1 - 2 := by
    have := forbid z (by omega)
    omega
  have hx0b := (hf x0 (fun _ => false)).2 hx0
  exact no_skip a1 a2 (t2 - b2 k) (t1 - 1) m hu1 x0 z (by omega) (by omega) (by omega) (by omega) forbid

/-- Theorem 3, AND case: both neurons relevant ⇒ every inert weight is zero -/
theorem theorem3_and (a1 b1 a2 b2 : Nat → Int) (t1 t2 : Int) (m u : Nat)
    (hu1 : UnitW a1 m) (hu2 : UnitW a2 m) (hb1 : UnitW b1 u) (hb2 : UnitW b2 u)
    (f : (Nat → Bool) → Bool)
    (hf : ∀ x y, (t1 ≤ dot a1 x m + dot b1 y u ∧ t2 ≤ dot a2 x m + dot b2 y u) ↔ f x = true)
    (x0 : Nat → Bool) (hx0 : f x0 = true)
    (z1 : Nat → Bool) (hz1 : f z1 = false) (hz1' : t1 ≤ dot a1 z1 m)   -- f ≠ neuron 1 alone
    (z2 : Nat → Bool) (hz2 : f z2 = false) (hz2' : t2 ≤ dot a2 z2 m) : -- f ≠ neuron 2 alone
    ∀ k, k < u → b1 k = 0 ∧ b2 k = 0 := by
  intro k hk
  -- the swapped specification (neuron 2 first)
  have hf' : ∀ x y, (t2 ≤ dot a2 x m + dot b2 y u ∧ t1 ≤ dot a1 x m + dot b1 y u) ↔ f x = true := by
    intro x y; rw [← hf x y]; exact ⟨fun ⟨p, q⟩ => ⟨q, p⟩, fun ⟨p, q⟩ => ⟨q, p⟩⟩
  have n1 := no_neg a1 b1 a2 b2 t1 t2 m u k hk hu1 f hf x0 hx0 z2 hz2 hz2'
  have n2 := no_neg a2 b2 a1 b1 t2 t1 m u k hk hu2 f hf' x0 hx0 z1 hz1 hz1'
  have r1 := hb1 k hk
  have r2 := hb2 k hk
  have p1 := no_pos a1 b1 a2 b2 t1 t2 m u k hk hu1 (by omega) f hf x0 hx0 z2 hz2 hz2'
  have p2 := no_pos a2 b2 a1 b1 t2 t1 m u k hk hu2 (by omega) f hf' x0 hx0 z1 hz1 hz1'
  omega

/-! ### Theorem 3, OR case, by complementation -/

theorem dot_neg (a : Nat → Int) (x : Nat → Bool) (m : Nat) : dot (fun i => -a i) x m = - dot a x m := by
  induction m with
  | zero => rfl
  | succ n ih => simp only [dot, ih]; cases x n <;> simp <;> omega

theorem unit_neg (a : Nat → Int) (m : Nat) (h : UnitW a m) : UnitW (fun i => -a i) m := by
  intro i hi; have := h i hi; show -1 ≤ -a i ∧ -a i ≤ 1; constructor <;> omega

/-- Theorem 3, OR case: both neurons relevant ⇒ every inert weight is zero -/
theorem theorem3_or (a1 b1 a2 b2 : Nat → Int) (t1 t2 : Int) (m u : Nat)
    (hu1 : UnitW a1 m) (hu2 : UnitW a2 m) (hb1 : UnitW b1 u) (hb2 : UnitW b2 u)
    (f : (Nat → Bool) → Bool)
    (hf : ∀ x y, (t1 ≤ dot a1 x m + dot b1 y u ∨ t2 ≤ dot a2 x m + dot b2 y u) ↔ f x = true)
    (x0 : Nat → Bool) (hx0 : f x0 = false)
    (z1 : Nat → Bool) (hz1 : f z1 = true) (hz1' : dot a1 z1 m < t1)   -- f ≠ neuron 1 alone
    (z2 : Nat → Bool) (hz2 : f z2 = true) (hz2' : dot a2 z2 m < t2) : -- f ≠ neuron 2 alone
    ∀ k, k < u → b1 k = 0 ∧ b2 k = 0 := by
  have hf' : ∀ x y, (1 - t1 ≤ dot (fun i => -a1 i) x m + dot (fun i => -b1 i) y u ∧
                     1 - t2 ≤ dot (fun i => -a2 i) x m + dot (fun i => -b2 i) y u) ↔ (!f x) = true := by
    intro x y
    rw [dot_neg, dot_neg, dot_neg, dot_neg]
    have := hf x y
    cases hfx : f x <;> simp [hfx] at this ⊢ <;> omega
  have h := theorem3_and (fun i => -a1 i) (fun i => -b1 i) (fun i => -a2 i) (fun i => -b2 i)
    (1 - t1) (1 - t2) m u (unit_neg a1 m hu1) (unit_neg a2 m hu2) (unit_neg b1 u hb1) (unit_neg b2 u hb2)
    (fun x => !f x) hf' x0 (by simp [hx0]) z1 (by simp [hz1]) (by rw [dot_neg]; omega)
    z2 (by simp [hz2]) (by rw [dot_neg]; omega)
  intro k hk
  have := h k hk
  simp at this
  omega
