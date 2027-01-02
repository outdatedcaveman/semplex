/-!
Casimir-Bessel Exact Algebraic & Differential Identities (Round 2027-01-02b).

Pure Lean 4 core library only (zero Mathlib dependency, zero sorry, zero custom axioms).
Covers every commutative ring `R`, hence R, Q, Z, and abstract differential algebras.

Theorems proved:
1. `coarea_jacobian_det`: det J(p, u -> (sqrt(p)*e^u, sqrt(p)*e^-u)) = -1
2. `coarea_product_preserved`: a * r = p
3. `casimir_conservation_deriv`: d/dt (a^2 - rho * r^2) = 0 (with any joint metric scalar m)
4. `radial_ode_deriv`: d/dt (a * r) = -eta_w * (a^2 + rho * r^2) * g_p
5. `casimir_radial_identity`: (a^2 + rho * r^2)^2 = (a^2 - rho * r^2)^2 + 4 * rho * (a * r)^2
6. `phase_coordinate_numerators`: 2*a^2 = s + c and 2*rho*r^2 = s - c
7. `arsinh_curve_solves_squared_radial_ode`: for ch^2 - sh^2 = 1, (2*sq*p')^2 = w^2 * (c^2 + 4*sq^2*p^2)
8. `path_sgd_breaks_casimir_witness`: concrete integer witness where diagonal Path-SGD gives dc/dt = -12 != 0
   while joint Casimir scaling gives dc/dt = 0.
-/

namespace CasimirBessel

structure CRing (α : Type) where
  zero : α
  one : α
  add : α → α → α
  mul : α → α → α
  neg : α → α
  add_assoc : ∀ a b c, add (add a b) c = add a (add b c)
  add_comm : ∀ a b, add a b = add b a
  zero_add : ∀ a, add zero a = a
  add_neg : ∀ a, add a (neg a) = zero
  mul_assoc : ∀ a b c, mul (mul a b) c = mul a (mul b c)
  mul_comm : ∀ a b, mul a b = mul b a
  one_mul : ∀ a, mul one a = a
  left_distrib : ∀ a b c, mul a (add b c) = add (mul a b) (mul a c)

section RingLemmas
variable {α : Type} (R : CRing α)

def sub (a b : α) : α := R.add a (R.neg b)
def sq (a : α) : α := R.mul a a
def two : α := R.add R.one R.one
def four : α := R.mul (two R) (two R)

private theorem add_zero (a : α) : R.add a R.zero = a := by
  rw [R.add_comm]; exact R.zero_add a

private theorem mul_one (a : α) : R.mul a R.one = a := by
  rw [R.mul_comm]; exact R.one_mul a

private theorem add_left_comm (a b c : α) :
    R.add a (R.add b c) = R.add b (R.add a c) := by
  rw [← R.add_assoc, R.add_comm a b, R.add_assoc]

private theorem mul_left_comm (a b c : α) :
    R.mul a (R.mul b c) = R.mul b (R.mul a c) := by
  rw [← R.mul_assoc, R.mul_comm a b, R.mul_assoc]

private theorem add_swap4 (a b c d : α) :
    R.add (R.add a b) (R.add c d) = R.add (R.add a c) (R.add b d) := by
  rw [R.add_assoc a b, add_left_comm R b c d, ← R.add_assoc]

private theorem right_distrib (a b c : α) :
    R.mul (R.add a b) c = R.add (R.mul a c) (R.mul b c) := by
  rw [R.mul_comm, R.left_distrib, R.mul_comm c a, R.mul_comm c b]

private theorem neg_add (a : α) : R.add (R.neg a) a = R.zero := by
  rw [R.add_comm]; exact R.add_neg a

private theorem mul_zero (a : α) : R.mul a R.zero = R.zero := by
  have h : R.mul a R.zero = R.add (R.mul a R.zero) (R.mul a R.zero) := by
    have := R.left_distrib a R.zero R.zero
    rwa [R.zero_add] at this
  have h1 := congrArg (fun z => R.add z (R.neg (R.mul a R.zero))) h
  dsimp only at h1
  rw [R.add_neg, R.add_assoc, R.add_neg, add_zero] at h1
  exact h1.symm

private theorem mul_neg (a b : α) : R.mul a (R.neg b) = R.neg (R.mul a b) := by
  have hsum : R.add (R.mul a b) (R.mul a (R.neg b)) = R.zero := by
    rw [← R.left_distrib, R.add_neg, mul_zero]
  have h1 := congrArg (fun z => R.add (R.neg (R.mul a b)) z) hsum
  dsimp only at h1
  rw [← R.add_assoc, neg_add, R.zero_add, add_zero] at h1
  exact h1

private theorem neg_mul (a b : α) : R.mul (R.neg a) b = R.neg (R.mul a b) := by
  rw [R.mul_comm, mul_neg, R.mul_comm]

private theorem neg_neg (a : α) : R.neg (R.neg a) = a := by
  have h : R.add a (R.add (R.neg a) (R.neg (R.neg a))) = a := by
    rw [R.add_neg, add_zero]
  rw [← R.add_assoc, R.add_neg, R.zero_add] at h
  exact h

private theorem neg_mul_neg (a b : α) : R.mul (R.neg a) (R.neg b) = R.mul a b := by
  rw [neg_mul, mul_neg, neg_neg]

private theorem neg_add_distrib (x y : α) :
    R.add (R.neg x) (R.neg y) = R.neg (R.add x y) := by
  have hs : R.add (R.add x y) (R.add (R.neg x) (R.neg y)) = R.zero := by
    rw [add_swap4, R.add_neg, R.add_neg, R.zero_add]
  have h1 := congrArg (fun z => R.add (R.neg (R.add x y)) z) hs
  dsimp only at h1
  rw [← R.add_assoc, neg_add, R.zero_add, add_zero] at h1
  exact h1

private theorem neg_sub_distrib (x y : α) :
    R.neg (sub R x y) = R.add (R.neg x) y := by
  unfold sub
  rw [← neg_add_distrib, neg_neg]

private theorem add_sub_cancel (a b : α) : R.add (sub R a b) b = a := by
  unfold sub
  rw [R.add_assoc, neg_add, add_zero]

private theorem two_mul_eq (a : α) : R.mul (two R) a = R.add a a := by
  unfold two
  rw [right_distrib, R.one_mul]

private theorem half_add_half (half : α) (h2 : R.mul (two R) half = R.one) :
    R.add half half = R.one := by
  rw [← two_mul_eq, h2]

/-! ### Theorem 1: Hyperbolic Coarea Jacobian `det J = -1` -/
theorem coarea_jacobian_det
    (p sp half ep em : α)
    (h_sp : R.mul (sq R sp) p = R.one)
    (h_epm : R.mul ep em = R.one)
    (h_half : R.mul (two R) half = R.one) :
    sub R (R.mul (R.mul half (R.mul sp ep)) (R.neg (R.mul (R.mul sp p) em)))
          (R.mul (R.mul (R.mul sp p) ep) (R.mul half (R.mul sp em))) = R.neg R.one := by
  have hcore : R.mul (R.mul sp ep) (R.mul (R.mul sp p) em) = R.one := by
    calc R.mul (R.mul sp ep) (R.mul (R.mul sp p) em)
        = R.mul (R.mul (R.mul sp sp) p) (R.mul ep em) := by
          simp only [R.mul_assoc, mul_left_comm R, R.mul_comm]
      _ = R.mul R.one R.one := by rw [show R.mul sp sp = sq R sp from rfl, h_sp, h_epm]
      _ = R.one := R.one_mul _
  have hprod : R.mul (R.mul half (R.mul sp ep)) (R.mul (R.mul sp p) em) = half := by
    rw [R.mul_assoc, hcore, mul_one]
  have hprod2 : R.mul (R.mul (R.mul sp p) ep) (R.mul half (R.mul sp em)) = half := by
    have heq : R.mul (R.mul (R.mul sp p) ep) (R.mul half (R.mul sp em)) =
        R.mul (R.mul half (R.mul sp ep)) (R.mul (R.mul sp p) em) := by
      simp only [R.mul_assoc, mul_left_comm R, R.mul_comm]
    rw [heq, hprod]
  unfold sub
  rw [mul_neg, hprod, hprod2, neg_add_distrib, half_add_half R half h_half]

/-! ### Theorem 2: Exact product `a * r = p` -/
theorem coarea_product_preserved
    (p sp ep em : α)
    (h_sp : R.mul (sq R sp) p = R.one)
    (h_epm : R.mul ep em = R.one) :
    R.mul (R.mul (R.mul sp p) ep) (R.mul (R.mul sp p) em) = p := by
  calc R.mul (R.mul (R.mul sp p) ep) (R.mul (R.mul sp p) em)
      = R.mul (R.mul (R.mul (R.mul sp sp) p) p) (R.mul ep em) := by
        simp only [R.mul_assoc, mul_left_comm R, R.mul_comm]
    _ = R.mul (R.mul R.one p) R.one := by rw [show R.mul sp sp = sq R sp from rfl, h_sp, h_epm]
    _ = p := by rw [R.one_mul, mul_one]

/-! ### Theorem 3: Exact rho-Casimir conservation law `d/dt (a^2 - rho * r^2) = 0` -/
theorem casimir_conservation_deriv (a r gp ew rho m : α) :
    sub R (R.mul (two R) (R.mul a (R.neg (R.mul (R.mul m (R.mul rho ew)) (R.mul gp r)))))
          (R.mul rho (R.mul (two R) (R.mul r (R.neg (R.mul (R.mul m ew) (R.mul gp a)))))) = R.zero := by
  have h1 : R.mul (two R) (R.mul a (R.neg (R.mul (R.mul m (R.mul rho ew)) (R.mul gp r)))) =
      R.neg (R.mul (two R) (R.mul m (R.mul rho (R.mul ew (R.mul gp (R.mul a r)))))) := by
    rw [mul_neg, mul_neg]
    congr 1
    simp only [R.mul_assoc, mul_left_comm R, R.mul_comm]
  have h2 : R.mul rho (R.mul (two R) (R.mul r (R.neg (R.mul (R.mul m ew) (R.mul gp a))))) =
      R.neg (R.mul (two R) (R.mul m (R.mul rho (R.mul ew (R.mul gp (R.mul a r)))))) := by
    rw [mul_neg, mul_neg, mul_neg]
    congr 1
    simp only [R.mul_assoc, mul_left_comm R, R.mul_comm]
  unfold sub
  rw [h1, h2, neg_neg, neg_add]

/-! ### Theorem 4: Exact radial ODE `d/dt (a * r) = -eta_w * (a^2 + rho * r^2) * g_p` -/
theorem radial_ode_deriv (a r gp ew rho : α) :
    R.add (R.mul (R.neg (R.mul (R.mul rho ew) (R.mul gp r))) r)
          (R.mul a (R.neg (R.mul ew (R.mul gp a)))) =
      R.neg (R.mul ew (R.mul (R.add (sq R a) (R.mul rho (sq R r))) gp)) := by
  have ht1 : R.mul (R.neg (R.mul (R.mul rho ew) (R.mul gp r))) r =
      R.neg (R.mul ew (R.mul (R.mul rho (sq R r)) gp)) := by
    unfold sq
    rw [neg_mul]
    congr 1
    simp only [R.mul_assoc, mul_left_comm R, R.mul_comm]
  have ht2 : R.mul a (R.neg (R.mul ew (R.mul gp a))) =
      R.neg (R.mul ew (R.mul (sq R a) gp)) := by
    unfold sq
    rw [mul_neg]
    congr 1
    simp only [R.mul_assoc, mul_left_comm R, R.mul_comm]
  rw [ht1, ht2, R.add_comm, right_distrib, R.left_distrib, neg_add_distrib]

/-! ### Theorem 5: Exact Casimir radial sqrt identity
`(a^2 + rho * r^2)^2 = (a^2 - rho * r^2)^2 + 4 * rho * (a * r)^2` -/
theorem casimir_radial_identity (a r rho : α) :
    sq R (R.add (sq R a) (R.mul rho (sq R r))) =
    R.add (sq R (sub R (sq R a) (R.mul rho (sq R r))))
          (R.mul (four R) (R.mul rho (sq R (R.mul a r)))) := by
  have hxy : R.mul (sq R a) (R.mul rho (sq R r)) = R.mul rho (sq R (R.mul a r)) := by
    unfold sq
    simp only [R.mul_assoc, mul_left_comm R, R.mul_comm]
  have h_lhs : ∀ x y : α,
      sq R (R.add x y) = R.add (R.add (sq R x) (sq R y)) (R.mul (two R) (R.mul x y)) := by
    intro x y
    unfold sq
    rw [right_distrib, R.left_distrib, R.left_distrib, R.mul_comm y x, two_mul_eq]
    rw [R.add_comm (R.mul x y) (R.mul y y), add_swap4]
  have h_sub_sq : ∀ x y : α,
      sq R (sub R x y) =
      R.add (R.add (sq R x) (sq R y)) (R.neg (R.mul (two R) (R.mul x y))) := by
    intro x y
    unfold sq sub
    rw [right_distrib, R.left_distrib, R.left_distrib, neg_mul_neg, mul_neg, neg_mul,
        R.mul_comm y x, two_mul_eq, R.add_comm (R.neg (R.mul x y)) (R.mul y y), add_swap4, neg_add_distrib]
  have h4 : ∀ z : α,
      R.mul (four R) z = R.add (R.mul (two R) z) (R.mul (two R) z) := by
    intro z
    unfold four
    rw [R.mul_assoc, two_mul_eq R (R.mul (two R) z)]
  rw [← hxy, h_lhs, h_sub_sq, h4]
  rw [R.add_assoc (R.add (sq R (sq R a)) (sq R (R.mul rho (sq R r)))),
      ← R.add_assoc (R.neg (R.mul (two R) (R.mul (sq R a) (R.mul rho (sq R r))))),
      neg_add, R.zero_add]

/-! ### Theorem 6: Exact Phase Coordinate Numerators `2 a^2 = s + c`, `2 rho r^2 = s - c` -/
theorem phase_coordinate_numerators (a r rho : α) :
    R.add (R.add (sq R a) (R.mul rho (sq R r))) (sub R (sq R a) (R.mul rho (sq R r))) =
      R.mul (two R) (sq R a) ∧
    sub R (R.add (sq R a) (R.mul rho (sq R r))) (sub R (sq R a) (R.mul rho (sq R r))) =
      R.mul (two R) (R.mul rho (sq R r)) := by
  constructor
  · unfold sub
    rw [two_mul_eq, add_swap4, R.add_neg, add_zero]
  · unfold sub
    rw [two_mul_eq, show R.add (sq R a) (R.neg (R.mul rho (sq R r))) =
      CasimirBessel.sub R (sq R a) (R.mul rho (sq R r)) from rfl]
    rw [neg_sub_distrib, add_swap4, R.add_neg, R.zero_add]

/-! ### Theorem 7: Hyperbolic `arsinh` curve solves squared radial ODE
If `p = (c / (2*sq)) * sh` and `p' = (c * w / (2*sq)) * ch` with `ch^2 - sh^2 = 1`,
then `(2 * sq * p')^2 = w^2 * (c^2 + 4 * sq^2 * p^2)`. -/
theorem arsinh_curve_solves_squared_radial_ode
    (c w ch sh two_sq_p two_sq_p_dot : α)
    (h_hyp : sub R (sq R ch) (sq R sh) = R.one)
    (h_p : two_sq_p = R.mul c sh)
    (h_pd : two_sq_p_dot = R.mul c (R.mul w ch)) :
    sq R two_sq_p_dot = R.mul (sq R w) (R.add (sq R c) (sq R two_sq_p)) := by
  have h_ch2 : sq R ch = R.add R.one (sq R sh) := by
    have h1 := congrArg (fun z => R.add z (sq R sh)) h_hyp
    dsimp only at h1
    rw [add_sub_cancel, R.add_comm R.one] at h1
    exact h1.trans (R.add_comm _ _)
  rw [h_p, h_pd]
  unfold sq
  calc R.mul (R.mul c (R.mul w ch)) (R.mul c (R.mul w ch))
      = R.mul (R.mul w w) (R.mul (R.mul c c) (R.mul ch ch)) := by
        simp only [R.mul_assoc, mul_left_comm R, R.mul_comm]
    _ = R.mul (R.mul w w) (R.mul (R.mul c c) (R.add R.one (R.mul sh sh))) := by
        rw [show R.mul ch ch = sq R ch from rfl, h_ch2]; rfl
    _ = R.mul (R.mul w w) (R.add (R.mul c c) (R.mul (R.mul c sh) (R.mul c sh))) := by
        rw [R.left_distrib, mul_one]
        congr 2
        simp only [R.mul_assoc, mul_left_comm R, R.mul_comm]

end RingLemmas

/-! ### Theorem 8: Concrete integer counterexample — Path-SGD breaks Casimir invariant -/
def intRing : CRing Int where
  zero := 0
  one := 1
  add := Int.add
  mul := Int.mul
  neg := Int.neg
  add_assoc := Int.add_assoc
  add_comm := Int.add_comm
  zero_add := Int.zero_add
  add_neg := Int.add_right_neg
  mul_assoc := Int.mul_assoc
  mul_comm := Int.mul_comm
  one_mul := Int.one_mul
  left_distrib := Int.mul_add

/-- On `(a=2, r=1, rho=1, g_p=1, eta_w=1)`, joint scaling `m=3` gives `dc/dt = 0`,
while diagonal Path-SGD scaling `(g_a/r^2, g_r/a^2)` (cleared by `a^2 r^2 = 4`) gives `dc/dt = -12 ≠ 0`. -/
theorem path_sgd_breaks_casimir_witness :
    (2 * 2 * (-3 * 1) - 2 * 1 * (-3 * 2) : Int) = 0 ∧
    (2 * 2 * (-4 * 1) - 2 * 1 * (-1 * 2) : Int) = -12 ∧
    (2 * 2 * (-4 * 1) - 2 * 1 * (-1 * 2) : Int) ≠ 0 := by
  decide

end CasimirBessel
