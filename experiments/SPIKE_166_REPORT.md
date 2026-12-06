# Spike 166: Syntax meets semantics: do semantic complexity measures predict what nets complete, and do they agree with the syntactic ones?

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 152–160 (P280–P287: the syntactic objective, the minimum ℓ₁ path norm, explains about 3/4 of n = 4 completions; circuit cost about 1/6 with tie credit). **Gaps:** A3, E2; the programme's founding position that syntax and semantics are logically connected, not independent.

## Why this test

Every objective tested so far is **syntactic**: it measures the size or norm of a *representation* (circuit cost, path norm, weight norm). The programme's founding position, against the Chomskyan independence of syntax and semantics, is that the two are connected at the core. For a Boolean completion the natural **semantic** measures describe the *function as meaning*, independent of any representation:

- **total influence** I(g) = Σᵢ Pr_x[g(x) ≠ g(x ⊕ eᵢ)]: how much the meaning changes under a minimal change of input (lower means more stable meaning);
- **minimal OBDD size**: the number of distinct subfunctions, minimised over the 24 variable orders. By the Myhill–Nerode theorem this is the number of *semantically distinct residual meanings* of the truth table read in that order. It is also the size of the smallest ordered decision diagram, a syntactic object. It is the clearest case where a syntactic size *equals* a semantic count;
- **junta size**: the number of relevant variables.

The test has two parts. Do the semantic measures predict the nets' choices? And do the syntactic and semantic measures agree, as the unification view predicts, so that each completes the other where it fails?

## Design

- **Data.** Spike 139's 200 tasks and nets.
- **Path norm of each full completion.** The LP of Spike 155 (its coarse dictionary), now with all 16 inputs as margin-1 constraints, for each of the 16 completions (3,200 LPs).
- **Semantic measures per completion:** I(g), OBDD(g) (minimum over orders of the total number of distinct subfunctions over levels 0–4), and junta size J(g).
- **Predictors of the nets' modal completion:**
  - the argmin of each measure, with tie credit (as in Spike 152);
  - **lexicographic combinations:** "syntax then semantics" (argmin path norm, ties broken by I) and "semantics then syntax" (argmin I, ties broken by path norm).
  - Path norms within 1% of the minimum count as tied.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H166.1 | A semantic measure alone predicts the nets' choice far better than circuit cost | max over {I, OBDD, J} of `mode_match` ≥ 0.50 | ≤ 0.256 (circuit cost + 0.10) |
| H166.2 | Syntax and semantics complete each other | best lexicographic combination ≥ 0.80 | ≤ 0.765 (path norm alone) |
| H166.3 | Syntax and semantics are connected at the core | mean over tasks of Spearman ρ(path norm, I) across a task's 16 completions ≥ 0.5 | ≤ 0.2 |

Anything else is *neither*.

**Pre-stated reading.**
- **H166.3 and H166.2 held:** the syntactic objective and the semantic stability of meaning are two faces of one preference, and together they predict the nets better than either alone. That would be the first quantitative support in this programme for the founding unification thesis. It would also make a new theorem target: the path norm as a bound on (or bounded by) total influence.
- **H166.3 broken:** in this setting syntax and semantics come apart, and the nets follow syntax.

## Commands

```
python -m experiments.spike166 run
python -m experiments.spike166 analyse
```

## Results

(to be filled after the run)
