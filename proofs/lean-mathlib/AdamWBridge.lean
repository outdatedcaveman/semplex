/-
  Gap C1 bridge: Theorem 15 for the concrete AdamW step on `Fin n → ℝ`.

  `CerpMathlib` proves that the i.i.d. centred Gaussian product measure is invariant under signed
  coordinate permutations, and that its pushforward through any *measurable, equivariant* map stays
  invariant (P169). This file removes those two hypotheses for training: it defines a concrete
  AdamW step (elementwise first and second moments, bias correction, decoupled weight decay) on a
  central-difference gradient of a loss `L`, and proves that the step, and the whole `k`-step
  trajectory from the Gaussian initialisation with zero moments, is measurable and equivariant,
  given only that `L` is measurable and invariant under the signed permutation (the task symmetry).

  Scope: the gradient is a central difference with step `h` (as in the discrete model of P160), not
  the analytic derivative. The readout is not fixed here: `theorem15_adamw_readout` takes a
  measurable equivariant readout, exactly as P169 does.
-/
import CerpMathlib

set_option linter.unnecessarySeqFocus false

open MeasureTheory

namespace CerpMathlib

variable {n : Nat}

/-- Unsigned permutation action: how elementwise second moments transform. -/
def permVec (σ : SignedPerm n) (v : Fin n → ℝ) : Fin n → ℝ := fun i => v (σ.invFun i)

theorem measurable_permVec (σ : SignedPerm n) : Measurable (permVec σ) :=
  measurable_pi_lambda _ fun i => measurable_pi_apply (σ.invFun i)

/-- The real sign attached to a Boolean sign bit. -/
def sgnR (b : Bool) : ℝ := if b then -1 else 1

theorem actRealVec_apply (σ : SignedPerm n) (v : Fin n → ℝ) (i : Fin n) :
    actRealVec σ v i = sgnR (σ.sgn i) * v (σ.invFun i) := by
  unfold actRealVec sgnR
  cases σ.sgn i <;> simp

theorem invFun_ne {σ : SignedPerm n} {k i : Fin n} (hk : k ≠ i) : σ.invFun k ≠ σ.invFun i := by
  intro h
  apply hk
  have := congrArg σ.toFun h
  rwa [σ.right_inv, σ.right_inv] at this

/-- The `i`-th coordinate basis vector of `Fin n → ℝ`. -/
def ei (i : Fin n) : Fin n → ℝ := fun j => if j = i then 1 else 0

/-- Moving a coordinate perturbation through the signed-permutation action. -/
theorem actRealVec_add_single (σ : SignedPerm n) (θ : Fin n → ℝ) (c : ℝ) (i : Fin n) :
    actRealVec σ θ + c • ei i =
      actRealVec σ (θ + (sgnR (σ.sgn i) * c) • ei (σ.invFun i)) := by
  funext k
  simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul, actRealVec_apply]
  by_cases hk : k = i
  · subst hk
    simp only [ei, if_true, mul_one]
    cases σ.sgn k <;> simp [sgnR] <;> ring
  · simp [ei, hk, invFun_ne hk]

/-- Central-difference gradient of `L` with step `h`. -/
noncomputable def cdGrad (L : (Fin n → ℝ) → ℝ) (h : ℝ) (θ : Fin n → ℝ) : Fin n → ℝ :=
  fun i => (L (θ + h • ei i) - L (θ + (-h) • ei i)) / (2 * h)

/-- The central-difference gradient of an invariant loss is equivariant. -/
theorem cdGrad_equivariant (σ : SignedPerm n) (L : (Fin n → ℝ) → ℝ)
    (hL : ∀ θ, L (actRealVec σ θ) = L θ) (h : ℝ) (θ : Fin n → ℝ) :
    cdGrad L h (actRealVec σ θ) = actRealVec σ (cdGrad L h θ) := by
  funext i
  rw [actRealVec_apply]
  simp only [cdGrad]
  rw [actRealVec_add_single σ θ h i, actRealVec_add_single σ θ (-h) i, hL, hL]
  cases σ.sgn i
  · simp [sgnR]
  · simp only [sgnR, if_true, neg_one_mul, neg_neg]
    ring

theorem measurable_cdGrad {L : (Fin n → ℝ) → ℝ} (hL : Measurable L) (h : ℝ) :
    Measurable (cdGrad L h) := by
  refine measurable_pi_lambda _ fun i => ?_
  have h1 : Measurable fun θ : Fin n → ℝ => θ + h • ei i :=
    (continuous_id.add continuous_const).measurable
  have h2 : Measurable fun θ : Fin n → ℝ => θ + (-h) • ei i :=
    (continuous_id.add continuous_const).measurable
  exact ((hL.comp h1).sub (hL.comp h2)).div_const _

/-- AdamW hyperparameters (`h` is the central-difference step). -/
structure AdamHyper where
  lr : ℝ
  wd : ℝ
  β1 : ℝ
  β2 : ℝ
  eps : ℝ
  h : ℝ

/-- Optimiser state: parameters, first moments, second moments. -/
abbrev St (n : Nat) := (Fin n → ℝ) × (Fin n → ℝ) × (Fin n → ℝ)

/-- First-moment update. -/
noncomputable def mNew (H : AdamHyper) (L : (Fin n → ℝ) → ℝ) (s : St n) : Fin n → ℝ :=
  fun i => H.β1 * s.2.1 i + (1 - H.β1) * cdGrad L H.h s.1 i

/-- Second-moment update. -/
noncomputable def vNew (H : AdamHyper) (L : (Fin n → ℝ) → ℝ) (s : St n) : Fin n → ℝ :=
  fun i => H.β2 * s.2.2 i + (1 - H.β2) * cdGrad L H.h s.1 i ^ 2

/-- One AdamW step at time `t` (bias correction `1 - β^t`, decoupled weight decay). -/
noncomputable def adamStep (H : AdamHyper) (L : (Fin n → ℝ) → ℝ) (t : ℕ) (s : St n) : St n :=
  (fun i => s.1 i - H.lr * (mNew H L s i / (1 - H.β1 ^ t) /
      (Real.sqrt (vNew H L s i / (1 - H.β2 ^ t)) + H.eps) + H.wd * s.1 i),
    mNew H L s, vNew H L s)

/-- Signed-permutation action on the optimiser state. -/
def actSt (σ : SignedPerm n) (s : St n) : St n :=
  (actRealVec σ s.1, actRealVec σ s.2.1, permVec σ s.2.2)

theorem mNew_equivariant (σ : SignedPerm n) (H : AdamHyper) (L : (Fin n → ℝ) → ℝ)
    (hL : ∀ θ, L (actRealVec σ θ) = L θ) (s : St n) :
    mNew H L (actSt σ s) = actRealVec σ (mNew H L s) := by
  funext i
  simp only [mNew, actSt, cdGrad_equivariant σ L hL, actRealVec_apply]
  ring

theorem vNew_equivariant (σ : SignedPerm n) (H : AdamHyper) (L : (Fin n → ℝ) → ℝ)
    (hL : ∀ θ, L (actRealVec σ θ) = L θ) (s : St n) :
    vNew H L (actSt σ s) = permVec σ (vNew H L s) := by
  funext i
  simp only [vNew, actSt, cdGrad_equivariant σ L hL, actRealVec_apply, permVec]
  cases σ.sgn i <;> simp [sgnR]

/-- The concrete AdamW step is equivariant, for any invariant loss. -/
theorem adamStep_equivariant (σ : SignedPerm n) (H : AdamHyper) (L : (Fin n → ℝ) → ℝ)
    (hL : ∀ θ, L (actRealVec σ θ) = L θ) (t : ℕ) (s : St n) :
    adamStep H L t (actSt σ s) = actSt σ (adamStep H L t s) := by
  have hm := mNew_equivariant σ H L hL s
  have hv := vNew_equivariant σ H L hL s
  simp only [adamStep, actSt] at *
  rw [hm, hv]
  refine Prod.ext ?_ (Prod.ext rfl rfl)
  funext i
  simp only [actRealVec_apply, permVec]
  cases σ.sgn i
  · simp [sgnR]
  · simp only [sgnR, if_true]
    ring

/-- The AdamW step is measurable whenever the loss is. -/
theorem measurable_adamStep (H : AdamHyper) {L : (Fin n → ℝ) → ℝ} (hL : Measurable L) (t : ℕ) :
    Measurable (adamStep (n := n) H L t) := by
  have hθ : Measurable fun s : St n => s.1 := measurable_fst
  have hm : Measurable fun s : St n => s.2.1 := measurable_fst.comp measurable_snd
  have hv : Measurable fun s : St n => s.2.2 := measurable_snd.comp measurable_snd
  have hg : Measurable fun s : St n => cdGrad L H.h s.1 := (measurable_cdGrad hL H.h).comp hθ
  have hgi : ∀ i, Measurable fun s : St n => cdGrad L H.h s.1 i :=
    fun i => (measurable_pi_apply i).comp hg
  have hmi : ∀ i, Measurable fun s : St n => mNew H L s i := fun i =>
    (((measurable_pi_apply i).comp hm).const_mul _).add ((hgi i).const_mul _)
  have hvi : ∀ i, Measurable fun s : St n => vNew H L s i := fun i =>
    (((measurable_pi_apply i).comp hv).const_mul _).add (((hgi i).pow_const 2).const_mul _)
  have hM : Measurable fun s : St n => mNew H L s := measurable_pi_lambda _ hmi
  have hV : Measurable fun s : St n => vNew H L s := measurable_pi_lambda _ hvi
  have hT : Measurable fun s : St n => (fun i => s.1 i - H.lr * (mNew H L s i / (1 - H.β1 ^ t) /
      (Real.sqrt (vNew H L s i / (1 - H.β2 ^ t)) + H.eps) + H.wd * s.1 i)) := by
    refine measurable_pi_lambda _ fun i => ?_
    have hθi : Measurable fun s : St n => s.1 i := (measurable_pi_apply i).comp hθ
    have hden : Measurable fun s : St n => Real.sqrt (vNew H L s i / (1 - H.β2 ^ t)) + H.eps :=
      (((hvi i).div_const _).sqrt).add_const _
    exact hθi.sub ((((hmi i).div_const _).div hden).add (hθi.const_mul _) |>.const_mul _)
  exact hT.prod_mk (hM.prod_mk hV)

/-- `k` AdamW steps, at times `1, …, k`. -/
noncomputable def adamRun (H : AdamHyper) (L : (Fin n → ℝ) → ℝ) : ℕ → St n → St n
  | 0, s => s
  | k + 1, s => adamStep H L (k + 1) (adamRun H L k s)

theorem adamRun_equivariant (σ : SignedPerm n) (H : AdamHyper) (L : (Fin n → ℝ) → ℝ)
    (hL : ∀ θ, L (actRealVec σ θ) = L θ) : ∀ (k : ℕ) (s : St n),
    adamRun H L k (actSt σ s) = actSt σ (adamRun H L k s)
  | 0, _ => rfl
  | k + 1, s => by
      simp only [adamRun]
      rw [adamRun_equivariant σ H L hL k s, adamStep_equivariant σ H L hL]

theorem measurable_adamRun (H : AdamHyper) {L : (Fin n → ℝ) → ℝ} (hL : Measurable L) :
    ∀ k : ℕ, Measurable (adamRun (n := n) H L k)
  | 0 => measurable_id
  | k + 1 => (measurable_adamStep H hL (k + 1)).comp (measurable_adamRun H hL k)

/-- Parameters after `k` AdamW steps from `θ` with zero moments. -/
noncomputable def trained (H : AdamHyper) (L : (Fin n → ℝ) → ℝ) (k : ℕ) (θ : Fin n → ℝ) :
    Fin n → ℝ :=
  (adamRun H L k (θ, 0, 0)).1

theorem actSt_init (σ : SignedPerm n) (θ : Fin n → ℝ) :
    actSt σ (θ, 0, 0) = (actRealVec σ θ, 0, 0) := by
  simp only [actSt]
  refine Prod.ext rfl (Prod.ext ?_ ?_) <;> funext i <;> simp [actRealVec_apply, permVec]

theorem trained_equivariant (σ : SignedPerm n) (H : AdamHyper) (L : (Fin n → ℝ) → ℝ)
    (hL : ∀ θ, L (actRealVec σ θ) = L θ) (k : ℕ) (θ : Fin n → ℝ) :
    trained H L k (actRealVec σ θ) = actRealVec σ (trained H L k θ) := by
  simp only [trained]
  rw [← actSt_init, adamRun_equivariant σ H L hL]
  rfl

theorem measurable_trained (H : AdamHyper) {L : (Fin n → ℝ) → ℝ} (hL : Measurable L) (k : ℕ) :
    Measurable (trained (n := n) H L k) := by
  have hinit : Measurable fun θ : Fin n → ℝ => ((θ, 0, 0) : St n) :=
    measurable_id.prod_mk measurable_const
  exact measurable_fst.comp ((measurable_adamRun H hL k).comp hinit)

/-- **Theorem 15 for concrete AdamW on `ℝⁿ` (gap C1 bridge).** For any measurable loss invariant
    under a signed coordinate permutation `σ`, the law of the parameters after `k` AdamW steps
    from an i.i.d. centred Gaussian initialisation (zero moments) is invariant under `σ`. No
    measurability or equivariance hypothesis on the training step remains. -/
theorem theorem15_adamw (v : NNReal) (σ : SignedPerm n) (H : AdamHyper)
    (L : (Fin n → ℝ) → ℝ) (hLm : Measurable L) (hL : ∀ θ, L (actRealVec σ θ) = L θ) (k : ℕ) :
    ((gaussianProd n v).map (trained H L k)).map (actRealVec σ) =
      (gaussianProd n v).map (trained H L k) :=
  gaussianProd_pushforward_equivariant v σ (trained H L k) (measurable_trained H hLm k)
    (trained_equivariant σ H L hL k)

/-- Readout version: with a measurable readout that is equivariant into a circuit space, the
    probability of reading out circuit `σ·c` after `k` AdamW steps equals that of `c`. -/
theorem theorem15_adamw_readout {C : Type*} [MeasurableSpace C] [MeasurableSingletonClass C]
    (v : NNReal) (σ : SignedPerm n) (H : AdamHyper) (L : (Fin n → ℝ) → ℝ) (hLm : Measurable L)
    (hL : ∀ θ, L (actRealVec σ θ) = L θ) (k : ℕ)
    (actC invC : C → C) (hC_left : ∀ c, invC (actC c) = c) (hactC : Measurable actC)
    (R : (Fin n → ℝ) → C) (hRm : Measurable R) (hReq : ∀ θ, R (actRealVec σ θ) = actC (R θ))
    (tgt : C) :
    (gaussianProd n v).map (R ∘ trained H L k) {actC tgt} =
      (gaussianProd n v).map (R ∘ trained H L k) {tgt} :=
  theorem15_gaussian_circuit_mass_eq v σ actC invC hC_left hactC (R ∘ trained H L k)
    (hRm.comp (measurable_trained H hLm k))
    (fun θ => by simp only [Function.comp, trained_equivariant σ H L hL k, hReq]) tgt

end CerpMathlib
