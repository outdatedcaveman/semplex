/-
  Theorem 4 of research/NETWORK_CODIMENSION.md (inert-support bounds for [2,1] threshold networks,
  any weight range W). Lean 4 core only.  Check with:  lean proofs/lean/NetworkTheorem4.lean

  Vectors y : Nat → Bool are read on the first u coordinates; weights b : Nat → Int.
  * `carrier_general` (Theorem 4(a)): a neuron [a·x + b·y ≥ t] that computes a non-constant f(x)
    for every y has ‖b‖₁ < a·x₁ − a·x₀ for any x₁ ∈ f⁻¹(1), x₀ ∉ f⁻¹(1).
  * `greedy` : the combinatorial core of Theorem 4(b): if |supp b₁| ≥ e₁, |supp b₂| ≥ e₂ and
    |supp b₁ ∪ supp b₂| ≥ e₁ + e₂, one y satisfies ≥ e₁ entries of b₁ and ≥ e₂ entries of b₂.
  * `theorem4b` : for an AND of two neurons computing a non-constant f, with x₁ ∈ f⁻¹(1),
    x₀ ∉ f⁻¹(1) and Dᵢ = aᵢ·x₁ − aᵢ·x₀:  |supp b₁| < D₁ ∨ |supp b₂| < D₂ ∨ |supp b₁ ∪ supp b₂| < D₁ + D₂.
  * `dot_diff_le` : Dᵢ ≤ Σ |aᵢ|, so with weights in [−W, W] every Dᵢ ≤ mW and the minimum support is
    at most 2mW − 1 (`theorem4b_W`).
-/
namespace T4

def dot (a : Nat → Int) (x : Nat → Bool) : Nat → Int
  | 0 => 0
  | k + 1 => dot a x k + (if x k then a k else 0)

def negsum (b : Nat → Int) : Nat → Int
  | 0 => 0
  | k + 1 => negsum b k + (if b k < 0 then -b k else 0)

def possum (b : Nat → Int) : Nat → Int
  | 0 => 0
  | k + 1 => possum b k + (if 0 < b k then b k else 0)

def l1 (b : Nat → Int) : Nat → Int
  | 0 => 0
  | k + 1 => l1 b k + (if b k < 0 then -b k else b k)

/-- weight of the entries of b that y satisfies -/
def sw (b : Nat → Int) (y : Nat → Bool) : Nat → Int
  | 0 => 0
  | k + 1 => sw b y k + (if 0 < b k then (if y k then b k else 0)
                         else if b k < 0 then (if y k then 0 else -b k) else 0)

/-- number of entries of b that y satisfies -/
def cnt (b : Nat → Int) (y : Nat → Bool) : Nat → Nat
  | 0 => 0
  | k + 1 => cnt b y k + (if b k ≠ 0 ∧ y k = decide (0 < b k) then 1 else 0)

def supp (b : Nat → Int) : Nat → Nat
  | 0 => 0
  | k + 1 => supp b k + (if b k ≠ 0 then 1 else 0)

def uni (b c : Nat → Int) : Nat → Nat
  | 0 => 0
  | k + 1 => uni b c k + (if b k ≠ 0 ∨ c k ≠ 0 then 1 else 0)

def both (b c : Nat → Int) : Nat → Nat
  | 0 => 0
  | k + 1 => both b c k + (if b k ≠ 0 ∧ c k ≠ 0 then 1 else 0)

theorem uni_eq (b c : Nat → Int) (u : Nat) : uni b c u + both b c u = supp b u + supp c u := by
  induction u with
  | zero => rfl
  | succ k ih =>
    simp only [uni, both, supp]
    by_cases h1 : b k = 0 <;> by_cases h2 : c k = 0 <;> simp [h1, h2] <;> omega

theorem both_le (b c : Nat → Int) (u : Nat) : both b c u ≤ supp c u := by
  induction u with
  | zero => simp [both, supp]
  | succ k ih =>
    simp only [both, supp]
    by_cases h1 : b k = 0 <;> by_cases h2 : c k = 0 <;> simp [h1, h2] <;> omega

theorem sw_eq (b : Nat → Int) (y : Nat → Bool) (u : Nat) : sw b y u = dot b y u + negsum b u := by
  induction u with
  | zero => rfl
  | succ k ih =>
    simp only [sw, dot, negsum, ih]
    by_cases h1 : 0 < b k
    · have : ¬ b k < 0 := by omega
      cases y k <;> simp [h1, this] <;> omega
    · by_cases h2 : b k < 0
      · cases y k <;> simp [h1, h2] <;> omega
      · have : b k = 0 := by omega
        cases y k <;> simp [this]

theorem cnt_le_sw (b : Nat → Int) (y : Nat → Bool) (u : Nat) : (cnt b y u : Int) ≤ sw b y u := by
  induction u with
  | zero => simp [cnt, sw]
  | succ k ih =>
    simp only [cnt, sw]
    by_cases h1 : 0 < b k
    · cases hy : y k <;> simp [h1, hy, show b k ≠ 0 by omega] <;> omega
    · by_cases h2 : b k < 0
      · cases hy : y k <;> simp [h1, h2, hy, show b k ≠ 0 by omega] <;> omega
      · have : b k = 0 := by omega
        simp [this]; omega

theorem l1_eq (b : Nat → Int) (u : Nat) : l1 b u = possum b u + negsum b u := by
  induction u with
  | zero => rfl
  | succ k ih =>
    simp only [l1, possum, negsum, ih]
    by_cases h1 : 0 < b k
    · simp [h1, show ¬ b k < 0 by omega]; omega
    · by_cases h2 : b k < 0
      · simp [h1, h2]; omega
      · have : b k = 0 := by omega
        simp [this]

theorem supp_le_l1 (b : Nat → Int) (u : Nat) : (supp b u : Int) ≤ l1 b u := by
  induction u with
  | zero => simp [supp, l1]
  | succ k ih =>
    simp only [supp, l1]
    by_cases h : b k = 0
    · simp [h]; omega
    · by_cases h2 : b k < 0 <;> simp [h, h2] <;> omega

/-- y switching on exactly the positive entries maximises b·y -/
theorem dot_max (b : Nat → Int) (u : Nat) : dot b (fun k => decide (0 < b k)) u = possum b u := by
  induction u with
  | zero => rfl
  | succ k ih =>
    simp only [dot, possum, ih]
    by_cases h : 0 < b k <;> simp [h]

/-- y switching on exactly the negative entries minimises b·y -/
theorem dot_min (b : Nat → Int) (u : Nat) : dot b (fun k => decide (b k < 0)) u = - negsum b u := by
  induction u with
  | zero => rfl
  | succ k ih =>
    simp only [dot, negsum, ih]
    by_cases h : b k < 0 <;> simp [h]; omega

theorem cnt_all (b : Nat → Int) (u : Nat) : cnt b (fun k => decide (0 < b k)) u = supp b u := by
  induction u with
  | zero => rfl
  | succ k ih => simp only [cnt, supp, ih]; by_cases h : b k = 0 <;> simp [h]

theorem cnt_congr (b : Nat → Int) (y y' : Nat → Bool) (u : Nat) (h : ∀ i, i < u → y i = y' i) :
    cnt b y u = cnt b y' u := by
  induction u with
  | zero => rfl
  | succ k ih => simp only [cnt, ih (fun i hi => h i (by omega)), h k (by omega)]

def setAt (y : Nat → Bool) (k : Nat) (v : Bool) : Nat → Bool := fun i => if i = k then v else y i

theorem cnt_setAt (b : Nat → Int) (y : Nat → Bool) (k : Nat) (v : Bool) :
    cnt b (setAt y k v) k = cnt b y k :=
  cnt_congr b _ _ k (fun i hi => by simp [setAt, show i ≠ k by omega])

/-- combinatorial core of Theorem 4(b) -/
theorem greedy (b c : Nat → Int) : ∀ u e1 e2 : Nat,
    e1 ≤ supp b u → e2 ≤ supp c u → e1 + e2 ≤ uni b c u →
    ∃ y, e1 ≤ cnt b y u ∧ e2 ≤ cnt c y u := by
  intro u
  induction u with
  | zero =>
    intro e1 e2 h1 h2 _
    simp [supp] at h1 h2
    exact ⟨fun _ => false, by simp [cnt, h1], by simp [cnt, h2]⟩
  | succ k ih =>
    intro e1 e2 h1 h2 h3
    by_cases e10 : e1 = 0
    · subst e10
      exact ⟨fun i => decide (0 < c i), by omega, by rw [cnt_all]; omega⟩
    by_cases e20 : e2 = 0
    · subst e20
      exact ⟨fun i => decide (0 < b i), by rw [cnt_all]; omega, by omega⟩
    have hUk := uni_eq b c k
    simp only [supp, uni] at h1 h2 h3
    by_cases hb : b k = 0 <;> by_cases hc : c k = 0
    · -- coordinate k unused
      simp [hb, hc] at h1 h2 h3
      obtain ⟨y, hy1, hy2⟩ := ih e1 e2 h1 h2 h3
      exact ⟨y, by simp only [cnt]; omega, by simp only [cnt]; omega⟩
    · -- only c
      simp [hb, hc] at h1 h2 h3
      obtain ⟨y, hy1, hy2⟩ := ih e1 (e2 - 1) h1 (by omega) (by omega)
      refine ⟨setAt y k (decide (0 < c k)), ?_, ?_⟩
      · simp only [cnt, cnt_setAt]; omega
      · simp only [cnt, cnt_setAt]; simp [setAt, hc]; omega
    · -- only b
      simp [hb, hc] at h1 h2 h3
      obtain ⟨y, hy1, hy2⟩ := ih (e1 - 1) e2 (by omega) h2 (by omega)
      refine ⟨setAt y k (decide (0 < b k)), ?_, ?_⟩
      · simp only [cnt, cnt_setAt]; simp [setAt, hb]; omega
      · simp only [cnt, cnt_setAt]; omega
    · -- both non-zero
      simp [hb, hc] at h1 h2 h3
      by_cases same : decide (0 < b k) = decide (0 < c k)
      · obtain ⟨y, hy1, hy2⟩ := ih (e1 - 1) (e2 - 1) (by omega) (by omega) (by omega)
        refine ⟨setAt y k (decide (0 < b k)), ?_, ?_⟩
        · simp only [cnt, cnt_setAt]; simp [setAt, hb]; omega
        · simp only [cnt, cnt_setAt]; simp [setAt, hc, same]; omega
      · by_cases roomc : e2 ≤ supp c k
        · obtain ⟨y, hy1, hy2⟩ := ih (e1 - 1) e2 (by omega) roomc (by omega)
          refine ⟨setAt y k (decide (0 < b k)), ?_, ?_⟩
          · simp only [cnt, cnt_setAt]; simp [setAt, hb]; omega
          · simp only [cnt, cnt_setAt]; omega
        · have hb2 : e1 ≤ supp b k := by omega
          obtain ⟨y, hy1, hy2⟩ := ih e1 (e2 - 1) hb2 (by omega) (by omega)
          refine ⟨setAt y k (decide (0 < c k)), ?_, ?_⟩
          · simp only [cnt, cnt_setAt]; omega
          · simp only [cnt, cnt_setAt]; simp [setAt, hc]; omega

/-- Theorem 4(b), threshold form: two neurons that are never jointly on at x₀ -/
theorem core (b c : Nat → Int) (u : Nat) (e1 e2 : Int)
    (never : ∀ y, ¬ (e1 ≤ sw b y u ∧ e2 ≤ sw c y u)) :
    (supp b u : Int) < e1 ∨ (supp c u : Int) < e2 ∨ (uni b c u : Int) < e1 + e2 := by
  apply Classical.byContradiction
  intro hno
  have h1 : e1 ≤ supp b u := by omega
  have h2 : e2 ≤ supp c u := by omega
  have h3 : e1 + e2 ≤ uni b c u := by omega
  by_cases p1 : e1 ≤ 0
  · have := cnt_le_sw c (fun k => decide (0 < c k)) u
    have := cnt_le_sw b (fun k => decide (0 < c k)) u
    rw [cnt_all] at *
    exact never (fun k => decide (0 < c k)) ⟨by omega, by omega⟩
  by_cases p2 : e2 ≤ 0
  · have := cnt_le_sw b (fun k => decide (0 < b k)) u
    have := cnt_le_sw c (fun k => decide (0 < b k)) u
    rw [cnt_all] at *
    exact never (fun k => decide (0 < b k)) ⟨by omega, by omega⟩
  have q1 := Int.toNat_of_nonneg (show 0 ≤ e1 by omega)
  have q2 := Int.toNat_of_nonneg (show 0 ≤ e2 by omega)
  obtain ⟨y, hy1, hy2⟩ := greedy b c u e1.toNat e2.toNat (by omega) (by omega) (by omega)
  have := cnt_le_sw b y u
  have := cnt_le_sw c y u
  exact never y ⟨by omega, by omega⟩

/-- Theorem 4(a), generalised carrier lemma -/
theorem carrier_general (a b : Nat → Int) (t : Int) (m u : Nat) (f : (Nat → Bool) → Bool)
    (hf : ∀ x y, (t ≤ dot a x m + dot b y u) ↔ f x = true)
    (x1 x0 : Nat → Bool) (h1 : f x1 = true) (h0 : f x0 = false) :
    l1 b u < dot a x1 m - dot a x0 m := by
  have k1 := (hf x1 (fun k => decide (b k < 0))).2 h1
  have k0 : ¬ (t ≤ dot a x0 m + dot b (fun k => decide (0 < b k)) u) := by
    intro h; have := (hf x0 _).1 h; rw [h0] at this; exact Bool.noConfusion this
  rw [dot_min] at k1; rw [dot_max] at k0
  rw [l1_eq]; omega

/-- Theorem 4(b): an AND of two neurons computing a non-constant f -/
theorem theorem4b (a1 b1 a2 b2 : Nat → Int) (t1 t2 : Int) (m u : Nat) (f : (Nat → Bool) → Bool)
    (hf : ∀ x y, (t1 ≤ dot a1 x m + dot b1 y u ∧ t2 ≤ dot a2 x m + dot b2 y u) ↔ f x = true)
    (x1 x0 : Nat → Bool) (h1 : f x1 = true) (h0 : f x0 = false) :
    (supp b1 u : Int) < dot a1 x1 m - dot a1 x0 m ∨ (supp b2 u : Int) < dot a2 x1 m - dot a2 x0 m ∨
    (uni b1 b2 u : Int) < (dot a1 x1 m - dot a1 x0 m) + (dot a2 x1 m - dot a2 x0 m) := by
  -- thresholds seen from x₀
  have m1 := ((hf x1 (fun k => decide (b1 k < 0))).2 h1).1
  have m2 := ((hf x1 (fun k => decide (b2 k < 0))).2 h1).2
  rw [dot_min] at m1 m2
  have never : ∀ y, ¬ (t1 - dot a1 x0 m + negsum b1 u ≤ sw b1 y u ∧
                       t2 - dot a2 x0 m + negsum b2 u ≤ sw b2 y u) := by
    intro y hy
    rw [sw_eq, sw_eq] at hy
    have := (hf x0 y).1 ⟨by omega, by omega⟩
    rw [h0] at this; exact Bool.noConfusion this
  have := core b1 b2 u _ _ never
  omega

theorem dot_diff_le (a : Nat → Int) (x z : Nat → Bool) (m : Nat) :
    dot a x m - dot a z m ≤ l1 a m := by
  induction m with
  | zero => simp [dot, l1]
  | succ k ih =>
    simp only [dot, l1]
    cases x k <;> cases z k <;> by_cases h : a k < 0 <;> simp [h] <;> omega

theorem l1_le (a : Nat → Int) (W : Int) (m : Nat) (hW : ∀ i, i < m → -W ≤ a i ∧ a i ≤ W) :
    l1 a m ≤ m * W := by
  induction m with
  | zero => simp [l1]
  | succ k ih =>
    have := ih (fun i hi => hW i (by omega))
    have hk := hW k (by omega)
    simp only [l1]
    have e : ((k + 1 : Nat) : Int) * W = (k : Int) * W + W := by
      push_cast; rw [Int.add_mul, Int.one_mul]
    rw [e]
    by_cases h : a k < 0 <;> simp [h] <;> omega

theorem l1_nonneg (a : Nat → Int) (m : Nat) : 0 ≤ l1 a m := by
  induction m with
  | zero => simp [l1]
  | succ k ih => simp only [l1]; by_cases h : a k < 0 <;> simp [h] <;> omega

/-- Theorem 4(b) with weights in [−W, W]: some inert support is at most 2mW − 1 -/
theorem theorem4b_W (a1 b1 a2 b2 : Nat → Int) (t1 t2 W : Int) (m u : Nat) (f : (Nat → Bool) → Bool)
    (hW1 : ∀ i, i < m → -W ≤ a1 i ∧ a1 i ≤ W) (hW2 : ∀ i, i < m → -W ≤ a2 i ∧ a2 i ≤ W)
    (hf : ∀ x y, (t1 ≤ dot a1 x m + dot b1 y u ∧ t2 ≤ dot a2 x m + dot b2 y u) ↔ f x = true)
    (x1 x0 : Nat → Bool) (h1 : f x1 = true) (h0 : f x0 = false) :
    (min (supp b1 u) (supp b2 u) : Int) ≤ 2 * ((m : Int) * W) - 1 := by
  have h := theorem4b a1 b1 a2 b2 t1 t2 m u f hf x1 x0 h1 h0
  have d1 := dot_diff_le a1 x1 x0 m
  have d2 := dot_diff_le a2 x1 x0 m
  have l1' := l1_le a1 W m hW1
  have l2' := l1_le a2 W m hW2
  have hU := uni_eq b1 b2 u
  have hB := both_le b1 b2 u
  have : (min (supp b1 u) (supp b2 u) : Int) ≤ supp b1 u := by omega
  have : (min (supp b1 u) (supp b2 u) : Int) ≤ supp b2 u := by omega
  have : (min (supp b1 u) (supp b2 u) : Int) ≤ uni b1 b2 u := by omega
  have z := l1_nonneg a1 m
  generalize (m : Int) * W = X at *
  rcases h with h | h | h <;> omega


/-! ### Theorem 5 core: a neuron with ≥ ‖a₁‖₁ inert coordinates outside the other's support
    forces the other neuron to compute f alone (so w*(f) ≤ 1). -/

def only1 (b c : Nat → Int) : Nat → Nat
  | 0 => 0
  | k + 1 => only1 b c k + (if b k ≠ 0 ∧ c k = 0 then 1 else 0)

theorem dot_congr_supp (b : Nat → Int) (y y' : Nat → Bool) (u : Nat)
    (h : ∀ k, k < u → b k ≠ 0 → y k = y' k) : dot b y u = dot b y' u := by
  induction u with
  | zero => rfl
  | succ k ih =>
    simp only [dot, ih (fun i hi hb => h i (by omega) hb)]
    by_cases hb : b k = 0
    · simp [hb]
    · rw [h k (by omega) hb]

theorem sw_ge_only (b c : Nat → Int) (y : Nat → Bool) (u : Nat)
    (h : ∀ k, k < u → c k = 0 → y k = decide (0 < b k)) : (only1 b c u : Int) ≤ sw b y u := by
  induction u with
  | zero => simp [only1, sw]
  | succ k ih =>
    have ih' := ih (fun i hi hc => h i (by omega) hc)
    simp only [only1, sw]
    by_cases hc : c k = 0
    · have hy := h k (by omega) hc
      by_cases h1 : 0 < b k
      · simp [hc, h1, hy, show b k ≠ 0 by omega]; omega
      · by_cases h2 : b k < 0
        · simp [hc, h1, h2, hy, show b k ≠ 0 by omega]; omega
        · have : b k = 0 := by omega
          simp [this]; omega
    · have hz : ¬ (b k ≠ 0 ∧ c k = 0) := fun h => hc h.2
      simp only [hz, if_false]
      by_cases h1 : 0 < b k
      · cases y k <;> simp [h1] <;> omega
      · by_cases h2 : b k < 0
        · cases y k <;> simp [h1, h2] <;> omega
        · simp [h1, h2]; omega

theorem theorem5_core (a1 b1 a2 b2 : Nat → Int) (t1 t2 : Int) (m u : Nat) (f : (Nat → Bool) → Bool)
    (hf : ∀ x y, (t1 ≤ dot a1 x m + dot b1 y u ∧ t2 ≤ dot a2 x m + dot b2 y u) ↔ f x = true)
    (x1 : Nat → Bool) (h1 : f x1 = true)
    (big : l1 a1 m ≤ only1 b1 b2 u) :
    ∀ x y, (t2 ≤ dot a2 x m + dot b2 y u) ↔ f x = true := by
  intro x y
  constructor
  · intro hg2
    cases hx : f x
    · exfalso
      let y' : Nat → Bool := fun k => if b2 k = 0 then decide (0 < b1 k) else y k
      have e2 : dot b2 y' u = dot b2 y u :=
        dot_congr_supp b2 y' y u (fun k _ hb => by simp [y', hb])
      have s1 := sw_ge_only b1 b2 y' u (fun k _ hc => by simp [y', hc])
      rw [sw_eq] at s1
      have m1 := ((hf x1 (fun k => decide (b1 k < 0))).2 h1).1
      rw [dot_min] at m1
      have d := dot_diff_le a1 x1 x m
      have := (hf x y').1 ⟨by omega, by omega⟩
      rw [hx] at this; exact Bool.noConfusion this
    · rfl
  · intro hx
    exact ((hf x y).2 hx).2


/-! ### Theorem 4′: evaluate at an edge of the cube, so the bounds do not depend on m -/

theorem dot_edge (a : Nat → Int) (x1 x0 : Nat → Bool) (j m : Nat) (W : Int)
    (hj : -W ≤ a j ∧ a j ≤ W) (hW : 0 ≤ W) (hx : ∀ i, i ≠ j → x1 i = x0 i) :
    dot a x1 m - dot a x0 m ≤ W := by
  have key : ∀ m, (j < m → -W ≤ dot a x1 m - dot a x0 m ∧ dot a x1 m - dot a x0 m ≤ W) ∧
                  (¬ j < m → dot a x1 m = dot a x0 m) := by
    intro m
    induction m with
    | zero => exact ⟨fun h => absurd h (by omega), fun _ => rfl⟩
    | succ k ih =>
      obtain ⟨ih1, ih2⟩ := ih
      by_cases hk : k = j
      · subst hk
        have e := ih2 (by omega)
        refine ⟨fun _ => ?_, fun h => absurd (by omega) h⟩
        simp only [dot, e]
        cases x1 k <;> cases x0 k <;> simp <;> omega
      · have ex := hx k hk
        refine ⟨fun h => ?_, fun h => ?_⟩
        · have := ih1 (by omega)
          simp only [dot, ex]; omega
        · simp only [dot, ex, ih2 (by omega)]
  by_cases h : j < m
  · exact ((key m).1 h).2
  · rw [(key m).2 h]; omega

/-- Theorem 4′(a′): at an edge, a lone neuron has ‖b‖₁ < W -/
theorem carrier_edge (a b : Nat → Int) (t W : Int) (m u j : Nat) (f : (Nat → Bool) → Bool)
    (hf : ∀ x y, (t ≤ dot a x m + dot b y u) ↔ f x = true)
    (x1 x0 : Nat → Bool) (h1 : f x1 = true) (h0 : f x0 = false)
    (hW : 0 ≤ W) (hj : -W ≤ a j ∧ a j ≤ W) (hx : ∀ i, i ≠ j → x1 i = x0 i) :
    l1 b u < W := by
  have := carrier_general a b t m u f hf x1 x0 h1 h0
  have := dot_edge a x1 x0 j m W hj hW hx
  omega

/-- Theorem 4′(b′): at an edge, some inert support is at most 2W − 1 -/
theorem theorem4b_edge (a1 b1 a2 b2 : Nat → Int) (t1 t2 W : Int) (m u j : Nat)
    (f : (Nat → Bool) → Bool)
    (hf : ∀ x y, (t1 ≤ dot a1 x m + dot b1 y u ∧ t2 ≤ dot a2 x m + dot b2 y u) ↔ f x = true)
    (x1 x0 : Nat → Bool) (h1 : f x1 = true) (h0 : f x0 = false)
    (hW : 0 ≤ W) (hj1 : -W ≤ a1 j ∧ a1 j ≤ W) (hj2 : -W ≤ a2 j ∧ a2 j ≤ W)
    (hx : ∀ i, i ≠ j → x1 i = x0 i) :
    (min (supp b1 u) (supp b2 u) : Int) ≤ 2 * W - 1 := by
  have h := theorem4b a1 b1 a2 b2 t1 t2 m u f hf x1 x0 h1 h0
  have d1 := dot_edge a1 x1 x0 j m W hj1 hW hx
  have d2 := dot_edge a2 x1 x0 j m W hj2 hW hx
  have hU := uni_eq b1 b2 u
  have hB := both_le b1 b2 u
  have : (min (supp b1 u) (supp b2 u) : Int) ≤ supp b1 u := by omega
  have : (min (supp b1 u) (supp b2 u) : Int) ≤ supp b2 u := by omega
  have : (min (supp b1 u) (supp b2 u) : Int) ≤ uni b1 b2 u := by omega
  rcases h with h | h | h <;> omega

end T4
