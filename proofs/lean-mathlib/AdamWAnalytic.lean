/-
  Gap C1 refinement: Theorem 15 for AdamW with the *analytic* gradient.

  `AdamWBridge` proves Theorem 15 for AdamW driven by a central-difference gradient. Here the
  gradient is the vector of partial derivatives, `∂ᵢL(θ) = deriv (t ↦ L (θ + t eᵢ)) 0`. No
  differentiability is assumed: where a partial derivative does not exist Mathlib's `deriv` is 0,
  and the statements still hold. The AdamW machinery is restated for an arbitrary gradient map `G`
  that is equivariant and measurable, and then instantiated with the partial-derivative gradient
  of any continuous loss invariant under the signed permutation.
-/
import AdamWBridge

open MeasureTheory

namespace CerpMathlib

variable {n : Nat}

/-- Gradient by partial derivatives (0 where a partial derivative does not exist). -/
noncomputable def pdGrad (L : (Fin n → ℝ) → ℝ) (θ : Fin n → ℝ) : Fin n → ℝ :=
  fun i => deriv (fun t : ℝ => L (θ + t • ei i)) 0

theorem pdGrad_equivariant (σ : SignedPerm n) (L : (Fin n → ℝ) → ℝ)
    (hL : ∀ θ, L (actRealVec σ θ) = L θ) (θ : Fin n → ℝ) :
    pdGrad L (actRealVec σ θ) = actRealVec σ (pdGrad L θ) := by
  funext i
  rw [actRealVec_apply]
  simp only [pdGrad]
  have hfun : (fun t : ℝ => L (actRealVec σ θ + t • ei i)) =
      fun t => L (θ + (sgnR (σ.sgn i) * t) • ei (σ.invFun i)) := by
    funext t
    rw [actRealVec_add_single σ θ t i, hL]
  rw [hfun]
  cases σ.sgn i
  · simp [sgnR]
  · simp only [sgnR, if_true, neg_one_mul]
    have h := deriv_comp_neg (fun u : ℝ => L (θ + u • ei (σ.invFun i))) (0 : ℝ)
    simp only [neg_zero] at h
    rw [h]

theorem measurable_pdGrad {L : (Fin n → ℝ) → ℝ} (hL : Continuous L) :
    Measurable (pdGrad (n := n) L) := by
  refine measurable_pi_lambda _ fun i => ?_
  let f : (Fin n → ℝ) → ℝ → ℝ := fun θ t => L (θ + t • ei i)
  have hf : Continuous (Function.uncurry f) :=
    hL.comp (continuous_fst.add (continuous_snd.smul continuous_const))
  exact (measurable_deriv_with_param hf).comp (measurable_id.prod_mk measurable_const)

/-! AdamW for an arbitrary gradient map `G`. -/

/-- First-moment update with gradient map `G`. -/
noncomputable def mNewG (H : AdamHyper) (G : (Fin n → ℝ) → Fin n → ℝ) (s : St n) : Fin n → ℝ :=
  fun i => H.β1 * s.2.1 i + (1 - H.β1) * G s.1 i

/-- Second-moment update with gradient map `G`. -/
noncomputable def vNewG (H : AdamHyper) (G : (Fin n → ℝ) → Fin n → ℝ) (s : St n) : Fin n → ℝ :=
  fun i => H.β2 * s.2.2 i + (1 - H.β2) * G s.1 i ^ 2

/-- One AdamW step at time `t` with gradient map `G`. -/
noncomputable def adamStepG (H : AdamHyper) (G : (Fin n → ℝ) → Fin n → ℝ) (t : ℕ) (s : St n) :
    St n :=
  (fun i => s.1 i - H.lr * (mNewG H G s i / (1 - H.β1 ^ t) /
      (Real.sqrt (vNewG H G s i / (1 - H.β2 ^ t)) + H.eps) + H.wd * s.1 i),
    mNewG H G s, vNewG H G s)

theorem adamStepG_equivariant (σ : SignedPerm n) (H : AdamHyper) (G : (Fin n → ℝ) → Fin n → ℝ)
    (hG : ∀ θ, G (actRealVec σ θ) = actRealVec σ (G θ)) (t : ℕ) (s : St n) :
    adamStepG H G t (actSt σ s) = actSt σ (adamStepG H G t s) := by
  have hm : mNewG H G (actSt σ s) = actRealVec σ (mNewG H G s) := by
    funext i
    simp only [mNewG, actSt, hG, actRealVec_apply]
    ring
  have hv : vNewG H G (actSt σ s) = permVec σ (vNewG H G s) := by
    funext i
    simp only [vNewG, actSt, hG, actRealVec_apply, permVec]
    cases σ.sgn i <;> simp [sgnR]
  simp only [adamStepG, actSt] at *
  rw [hm, hv]
  refine Prod.ext ?_ (Prod.ext rfl rfl)
  funext i
  simp only [actRealVec_apply, permVec]
  cases σ.sgn i
  · simp [sgnR]
  · simp only [sgnR, if_true]
    ring

theorem measurable_adamStepG (H : AdamHyper) {G : (Fin n → ℝ) → Fin n → ℝ} (hGm : Measurable G)
    (t : ℕ) : Measurable (adamStepG H G t) := by
  have hθ : Measurable fun s : St n => s.1 := measurable_fst
  have hm : Measurable fun s : St n => s.2.1 := measurable_fst.comp measurable_snd
  have hv : Measurable fun s : St n => s.2.2 := measurable_snd.comp measurable_snd
  have hg : Measurable fun s : St n => G s.1 := hGm.comp hθ
  have hgi : ∀ i, Measurable fun s : St n => G s.1 i := fun i => (measurable_pi_apply i).comp hg
  have hmi : ∀ i, Measurable fun s : St n => mNewG H G s i := fun i =>
    (((measurable_pi_apply i).comp hm).const_mul _).add ((hgi i).const_mul _)
  have hvi : ∀ i, Measurable fun s : St n => vNewG H G s i := fun i =>
    (((measurable_pi_apply i).comp hv).const_mul _).add (((hgi i).pow_const 2).const_mul _)
  have hM : Measurable fun s : St n => mNewG H G s := measurable_pi_lambda _ hmi
  have hV : Measurable fun s : St n => vNewG H G s := measurable_pi_lambda _ hvi
  have hT : Measurable fun s : St n => (fun i => s.1 i - H.lr * (mNewG H G s i / (1 - H.β1 ^ t) /
      (Real.sqrt (vNewG H G s i / (1 - H.β2 ^ t)) + H.eps) + H.wd * s.1 i)) := by
    refine measurable_pi_lambda _ fun i => ?_
    have hθi : Measurable fun s : St n => s.1 i := (measurable_pi_apply i).comp hθ
    have hden : Measurable fun s : St n => Real.sqrt (vNewG H G s i / (1 - H.β2 ^ t)) + H.eps :=
      (((hvi i).div_const _).sqrt).add_const _
    exact hθi.sub ((((hmi i).div_const _).div hden).add (hθi.const_mul _) |>.const_mul _)
  exact hT.prod_mk (hM.prod_mk hV)

/-- `k` AdamW steps with gradient map `G`. -/
noncomputable def adamRunG (H : AdamHyper) (G : (Fin n → ℝ) → Fin n → ℝ) : ℕ → St n → St n
  | 0, s => s
  | k + 1, s => adamStepG H G (k + 1) (adamRunG H G k s)

theorem adamRunG_equivariant (σ : SignedPerm n) (H : AdamHyper) (G : (Fin n → ℝ) → Fin n → ℝ)
    (hG : ∀ θ, G (actRealVec σ θ) = actRealVec σ (G θ)) : ∀ (k : ℕ) (s : St n),
    adamRunG H G k (actSt σ s) = actSt σ (adamRunG H G k s)
  | 0, _ => rfl
  | k + 1, s => by
      simp only [adamRunG]
      rw [adamRunG_equivariant σ H G hG k s, adamStepG_equivariant σ H G hG]

theorem measurable_adamRunG (H : AdamHyper) {G : (Fin n → ℝ) → Fin n → ℝ} (hGm : Measurable G) :
    ∀ k : ℕ, Measurable (adamRunG H G k)
  | 0 => measurable_id
  | k + 1 => (measurable_adamStepG H hGm (k + 1)).comp (measurable_adamRunG H hGm k)

/-- Parameters after `k` AdamW steps with gradient map `G`, from `θ` with zero moments. -/
noncomputable def trainedG (H : AdamHyper) (G : (Fin n → ℝ) → Fin n → ℝ) (k : ℕ)
    (θ : Fin n → ℝ) : Fin n → ℝ :=
  (adamRunG H G k (θ, 0, 0)).1

/-- **Theorem 15 for AdamW, any equivariant measurable gradient.** -/
theorem theorem15_adamw_general (v : NNReal) (σ : SignedPerm n) (H : AdamHyper)
    (G : (Fin n → ℝ) → Fin n → ℝ) (hGm : Measurable G)
    (hG : ∀ θ, G (actRealVec σ θ) = actRealVec σ (G θ)) (k : ℕ) :
    ((gaussianProd n v).map (trainedG H G k)).map (actRealVec σ) =
      (gaussianProd n v).map (trainedG H G k) := by
  have heq : ∀ θ, trainedG H G k (actRealVec σ θ) = actRealVec σ (trainedG H G k θ) := by
    intro θ
    simp only [trainedG]
    rw [← actSt_init, adamRunG_equivariant σ H G hG]
    rfl
  have hmeas : Measurable (trainedG H G k) := by
    have hinit : Measurable fun θ : Fin n → ℝ => ((θ, 0, 0) : St n) :=
      measurable_id.prod_mk measurable_const
    exact measurable_fst.comp ((measurable_adamRunG H hGm k).comp hinit)
  exact gaussianProd_pushforward_equivariant v σ (trainedG H G k) hmeas heq

/-- **Theorem 15 for AdamW with the analytic gradient.** For any continuous loss invariant under a
    signed coordinate permutation `σ`, the law of the parameters after `k` AdamW steps driven by
    the partial-derivative gradient, from an i.i.d. centred Gaussian initialisation with zero
    moments, is invariant under `σ`. No differentiability, equivariance or measurability
    hypothesis on the step is needed. -/
theorem theorem15_adamw_analytic (v : NNReal) (σ : SignedPerm n) (H : AdamHyper)
    (L : (Fin n → ℝ) → ℝ) (hLc : Continuous L) (hL : ∀ θ, L (actRealVec σ θ) = L θ) (k : ℕ) :
    ((gaussianProd n v).map (trainedG H (pdGrad L) k)).map (actRealVec σ) =
      (gaussianProd n v).map (trainedG H (pdGrad L) k) :=
  theorem15_adamw_general v σ H (pdGrad L) (measurable_pdGrad hLc) (pdGrad_equivariant σ L hL) k

end CerpMathlib
