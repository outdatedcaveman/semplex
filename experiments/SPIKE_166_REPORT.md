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

`experiments/results/spike166.json`; raw measures in `spike166_raw/measures.json` (3,200 full-data path-norm LPs and three semantic measures for every completion).

| predictor | completion = nets' mode |
|---|---|
| circuit cost (tie credit) | 0.156 |
| **path norm of the full completion** (1% ties) | **0.721** |
| total influence I (semantic) | 0.259 |
| minimal OBDD size (syntactic size = semantic residual count) | 0.236 |
| junta size J (semantic) | 0.131 |
| path norm, then I | 0.700 |
| I, then path norm | 0.465 |

Mean within-task Spearman ρ(path norm, total influence) over the 16 completions: **0.584**.

### Verdicts

- **H166.1 NEITHER.** The best semantic measure (total influence) predicts the nets' choice 25.9% of the time. That is above circuit cost (0.156) but just at the broken bar's neighbourhood (0.256), far below the 0.50 target.
- **H166.2 BROKEN.** Neither lexicographic combination beats the path norm alone (0.700 and 0.465 vs 0.765, Spike 155).
- **H166.3 HELD.** Within a task, the completions with small path norm are the ones with small total influence (ρ = 0.584, bar 0.5).

### What this means

- **Syntax and semantics are connected here, but not interchangeable.** The syntactic objective the nets follow (the ℓ₁ path norm of a realising network) is substantially correlated with a purely semantic property of the function: its total influence, i.e. how stable its meaning is under single-input changes. They are two faces of a related preference, as the unification thesis holds.
- **The nets choose by the syntactic face.** Total influence alone is a weak predictor (26%), and adding it to the path norm does not help. Where the two disagree, nets follow the path norm.
- **The Myhill–Nerode-type quantity (minimal OBDD size, a syntactic size equal to a semantic count) is not the nets' objective (24%).** The nets' syntax is a *weighted, continuous* one (norms of real-valued units), not the combinatorial syntax of decision diagrams.
- So for static Boolean completion the unification holds as a **correlation between levels**, with the dynamics acting on the syntactic level. The automata experiment (Spike 167) shows the converse arrangement for learned representations.
- **Note.** The path norm here is that of each *full* completion (argmin with 1% tolerance), 0.721, slightly below the partial-data LP of Spike 155 (0.765).
