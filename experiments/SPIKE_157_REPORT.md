# Spike 157: Does depth lower threshold-circuit cost at n = 5? An exact search over symmetric functions

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** P278 (at n = 4 depth never lowers threshold-circuit cost), Spike 146 (P270: no depth effect on parity completions at n = 6). **Gap:** A7 (targets that need depth).

## Why this test

Gap A7 asks how the mechanism behaves on targets that genuinely need depth. P278 shows that none exist at n = 4. Symmetric functions are the classic case where depth helps threshold circuits: a depth-2 circuit for a symmetric function needs roughly one hidden unit per label change along the Hamming weight. Whether depth 3 is already cheaper at n = 5 is unknown here. This spike settles it exactly, for all symmetric functions at n = 5, with the CP-SAT compiler.

## Design

- **Functions.** All symmetric Boolean functions of 5 inputs, given by their label on Hamming weights 0–5. Constants are excluded and each complement pair is taken once, leaving 31 functions.
- **Depth-2 cost.** The smallest hidden width w ∈ {1, …, 6} for which `netsolve.solve(f, 5, layered(5, [w]), W=4)` is `sat`. Smaller widths must be `unsat`; if any is `unknown`, the depth-2 cost is marked uncertain.
- **Depth-3 search.** All layer widths (w₁, w₂) with w₁ + w₂ < (depth-2 hidden width), via `layered(5, [w₁, w₂])` with W = 4.
- **Settings.** 20-second time limit per solve, 4 workers.
- A function is **depth-advantaged** if some depth-3 architecture is `sat` with fewer neurons than its depth-2 cost, and that depth-2 cost is certain.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H157.1 | Depth lowers threshold-circuit cost for some symmetric function at n = 5 | ≥ 1 depth-advantaged function | every function's cheaper depth-3 architectures are all `unsat` |
| H157.2 | Parity of 5 is depth-advantaged | parity5 depth-advantaged | all its cheaper depth-3 architectures `unsat` |

Anything else (unknowns blocking a decision) is *neither*. Weights are bounded (|w| ≤ 4), so "cost" means cost under this bound. That is stated as a limit.

**Pre-stated reading.**
- **H157.1 held:** A7 gets its first concrete depth-requiring targets at n = 5. They are the inputs for a follow-up running the Spike 146 protocol on them.
- **H157.1 broken:** at n = 5, within the weight bound, depth still does not lower cost for symmetric functions. Depth-requiring targets then start at n ≥ 6 or need a different family.

## Commands

```
python -m experiments.spike157 run
python -m experiments.spike157 analyse
```

## Results

`experiments/results/spike157.json`; raw solver statuses in `spike157_raw/results.json`. 31 symmetric functions.

- Depth-2 costs (hidden width): 1 for 5 functions, 2 for 10, 3 for 10, 4 for 5, and 5 for 1 (parity).
- **For 30 of the 31 functions every cheaper depth-3 architecture is `unsat`.**
- Parity of 5 (labels 101010 up to complement):
  - depth-2 widths 1–3 are `unsat`, width 4 is `unknown` (20 s time limit), width 5 is `sat`;
  - every depth-3 architecture with ≤ 4 hidden units — (1,1), (1,2), (1,3), (2,1), (2,2), (3,1) — is `unsat`.

### Verdicts

- **H157.1 NEITHER** by the pre-registered rule: parity's depth-2 cost is not certified, because width 4 timed out. In substance no advantage exists:
  - for the 30 certified functions, every depth-3 net with fewer neurons is proved impossible;
  - for parity, every depth-3 net with at most 4 hidden units is proved impossible, so depth 3 cannot beat depth 2 whatever the true depth-2 cost (4 or 5).
- **H157.2 NEITHER** by the same rule, with the same substance: parity of 5 is not depth-advantaged.

### What this means

- **Under the weight bound |w| ≤ 4, depth does not lower threshold-circuit cost for any symmetric function at n = 5.** With P278 (n = 4, all functions), depth-requiring targets do not exist at the sizes the atlas reaches, within this family and bound.
- This fits the empirical finding that depth changes nothing on parity completions (P270). It also moves A7 to larger n, or to non-symmetric families, where a full search is much more expensive.
- **Limits.** Weight bound |w| ≤ 4; one 20-second timeout; symmetric functions only; neuron count as cost.
