# Spike 170: An order-free Nerode measure for Boolean completions

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 166 (P293: semantic measures alone predict n = 4 completions weakly; minimal OBDD size 0.236, which depends on a variable order) and Spike 167 (P294: for automata, the Nerode structure organises learned geometry). **Gaps:** A3; the unification line.

## Why this test

For automata, Myhill–Nerode counts the meanings left after reading a prefix. The Boolean analogue in Spike 166, the minimal OBDD size, reads the variables in a fixed *order*. A network has no input order. The order-free analogue counts the residual meanings after fixing **any** set of inputs:

  N(g) = Σ_{S ⊆ [n]} #{distinct subfunctions g|_{x_S = a} : a ∈ {0,1}^{|S|}},

summed over all 16 subsets S. This is the total number of semantically distinct residual functions over all partial observations, a Nerode count without an order. If the nets' choice has a semantic face that mirrors the automata result, N(g) is its natural candidate.

## Design

- **Data.** Spike 139's 200 tasks and nets; Spike 166's per-completion path norms (frozen).
- **Measure.** N(g) for each of the 16 completions of each task.
- **Predictor.** The argmin of N with tie credit (Spike 152's scoring).
- **Correlation.** The mean within-task Spearman ρ between N and path norm.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H170.1 | The order-free Nerode count predicts the nets' choice | `mode_match`(N) ≥ 0.50 | ≤ 0.256 |
| H170.2 | It is the semantic face of the path norm | mean within-task ρ(N, path norm) ≥ 0.6 | ≤ 0.3 |
| H170.3 | Removing the order helps | `mode_match`(N) ≥ `mode_match`(OBDD) + 0.05 | ≤ `mode_match`(OBDD) |

`mode_match`(OBDD) is 0.236 (P293). Anything else is *neither*.

## Commands

```
python -m experiments.spike170 analyse
```

## Results

`experiments/results/spike170.json` (computed from frozen raw outputs of Spikes 139 and 166).

| measure | value |
|---|---|
| order-free Nerode count N: completion = nets' mode | **0.317** |
| minimal OBDD size (ordered, P293) | 0.236 |
| path norm (P293) | 0.721 |
| mean within-task ρ(N, path norm) | **0.613** |

### Verdicts

- **H170.1 NEITHER.** N predicts the nets' choice 31.7% of the time (bar 0.50, broken ≤ 0.256).
- **H170.2 HELD.** N and the path norm are correlated within tasks (ρ = 0.613, bar 0.6).
- **H170.3 HELD.** Removing the variable order raises prediction from 0.236 to 0.317 (+0.081, bar +0.05).

### What this means

- The order-free Nerode count is the best *semantic* predictor found (32%, against 26% for total influence and 24% for ordered OBDD size). It is also the one most tightly tied to the syntactic objective (ρ 0.61).
- Removing the order matters, as the unification view suggests. A network has no input order, and the semantic measure that respects this is closer to both the nets and their syntax.
- **The asymmetry of P293 stands.** For static Boolean completion the nets follow the syntactic norm. The semantic Nerode count is its correlate, not its replacement. So far, semantics organises *representations* (P294) but not *selection*.
