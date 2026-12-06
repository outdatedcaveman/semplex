/-
  Nerode rigidity: semantic minimality forbids symmetries.

  For a deterministic automaton with outputs (states S, letters A, transition δ, output O), call two
  states Nerode-equivalent when every input word leads them to the same output. If all
  Nerode-equivalent states are equal (the automaton is minimal in the Myhill–Nerode sense), then the
  only permutation of states that preserves outputs and commutes with every transition is the
  identity.

  Consequence for unpaired alignment (Spike 171; Syrota et al., arXiv 2611.11460): alignment from a
  shared metric is identifiable iff the data breaks every symmetry, and the semantic structure of a
  minimal automaton breaks every symmetry by itself.
-/
namespace CerpMathlib

/-- The state reached from `q` by reading the word `w`. -/
def runWord {S A : Type} (δ : S → A → S) : S → List A → S
  | q, [] => q
  | q, a :: w => runWord δ (δ q a) w

/-- Nerode equivalence: no word separates the outputs reached from `q` and `q'`. -/
def NerodeEquiv {S A : Type} (δ : S → A → S) (O : S → Bool) (q q' : S) : Prop := ∀ w : List A, O (runWord δ q w) = O (runWord δ q' w)

/-- A transition-commuting map commutes with reading any word. -/
theorem runWord_comm {S A : Type} (δ : S → A → S) (σ : S → S) (hδ : ∀ q a, σ (δ q a) = δ (σ q) a) :
    ∀ (w : List A) (q : S), runWord δ (σ q) w = σ (runWord δ q w)
  | [], _ => rfl
  | a :: w, q => by
      simp only [runWord]
      rw [← hδ q a]
      exact runWord_comm δ σ hδ w (δ q a)

/-- **Nerode rigidity.** In a Nerode-minimal automaton, every output-preserving, transition-commuting
    self-map of the states is the identity. -/
theorem nerode_rigid {S A : Type} (δ : S → A → S) (O : S → Bool) (σ : S → S) (hO : ∀ q, O (σ q) = O q) (hδ : ∀ q a, σ (δ q a) = δ (σ q) a)
    (hmin : ∀ q q', NerodeEquiv δ O q q' → q = q') : ∀ q, σ q = q := by
  intro q
  symm
  apply hmin
  intro w
  rw [runWord_comm δ σ hδ w q, hO]

end CerpMathlib
