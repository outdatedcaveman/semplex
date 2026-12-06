# Spike 190: Two-phase timing at width 8, the width of the original finding

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 43 (P152: kernel-sided early change, S ≈ 0.39–0.40, then Occam; n = 6, tanh, width 8) and Spike 177 (P309: no kernel-first phase in four cells at width 16). **Gaps:** A5 (E2).

## Why this test

P309 left one explanation open: width. Spike 43 used width 8, and Spike 177 used 16. This spike re-measures S(t) in Spike 177's four cells, with its tasks and recipe, at width 8. Only width and the init seed change.

S(t) is the share, among held-out inputs where the Occam completion and the kernel prediction disagree, where sign(z_t − z_0) points to the Occam label. A *two-phase* cell has S(1) ≤ 0.45 and S(3000) − S(1) ≥ 0.15, as in Spike 177.

## Hypothesis and kill criterion

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H190.1 | Two phases appear at width 8 | two-phase in ≥ 3 of 4 cells | in ≤ 1 |

Anything else is *neither*.

**Pre-stated reading.**
- **Held:** the kernel-first phase is a narrow-width effect, and A5 closes with that scope.
- **Broken:** the kernel-first phase was particular to Spike 43's cell. P152 is then refuted as a general claim at its own width too, and A5 is answered negatively: the Occam pull grows from the first step.

## Commands

```
python -m experiments.spike190 nets
python -m experiments.spike190 analyse
```
