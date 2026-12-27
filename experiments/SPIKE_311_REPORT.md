# Spike 311: can the inert-absorbing tasks be predicted from structure alone? (leaps L3 + L6)

**Date:** 2026-12-27 · **Status:** pre-registered (no analysis yet) · **Follows:** Spike 302 (P483), Proposition 11, `research/LEAPS.md` (L3, L6).

## Question

At m = 4, 160 of the 39,552 tasks needing three unit-weight neurons absorb inert weight (Spike 302). The one witness found works because two neurons cut out a slice {a·x = c} on which a third neuron's pre-activation skips a value (a parity gap). **Structural conjecture:** the absorbing tasks are *exactly* the three-neuron tasks f such that f or ¬f can be written as [a·x = c] ∧ [b·x ≥ t] with a, b ∈ {−1, 0, 1}⁴ and a gap, i.e. one of the threshold's two boundary values t − 1, t is not taken by b·x anywhere on the slice.

## Setup

- **Data.** Frozen Spike 302 counts (m = 4, u = 0, 1) and the three-neuron classification as in Spike 302.
- **Family A\*.** All f of the stated form with a, b ∈ {−1, 0, 1}⁴, c and t integers. The slice must be non-empty and the threshold must cut it non-trivially (f is neither empty nor the whole slice). Close under output complement.
- **Script.** `python -m experiments.spike311 analyse` → `experiments/results/spike311.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H311.1 | Every absorbing task is a slice-with-gap task | all 160 absorbing tasks lie in A\* | ≥ 10 absorbing tasks lie outside A\* |
| H311.2 | Every three-neuron slice-with-gap task absorbs | every three-neuron f in A\* is absorbing | ≥ 10 such f do not absorb |

Between 1 and 9 exceptions is NEITHER. Exceptions are listed.

**What a verdict means.**
- Both held: the inert spectrum's refinement of complexity (L3) has an exact arithmetic description, a parity gap on a two-neuron slice, and the "hidden capacity" of L6 is located.

## Results

(none yet)
