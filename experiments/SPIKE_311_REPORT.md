# Spike 311: can the inert-absorbing tasks be predicted from structure alone? (leaps L3 + L6)

**Date:** 2026-12-27 · **Status:** answered (H311.1 BROKEN, H311.2 HELD) · **Follows:** Spike 302 (P483), Proposition 11, `research/LEAPS.md` (L3, L6).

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

Run 2026-12-27 (`experiments/results/spike311.json`).

| ID | Verdict | Measured |
|---|---|---|
| H311.1 | **BROKEN** | 64 of the 160 absorbing tasks lie outside A\* (criterion: ≥ 10) |
| H311.2 | **HELD** | all 96 three-neuron tasks in A\* absorb (0 exceptions) |

**Reading.** The slice-with-gap mechanism is real and sufficient: every three-neuron task it produces absorbs inert weight, all with the same counts (N₀ = 384 → N₁ = 480). It is not the only mechanism, so the conjecture "exactly the slice-with-gap tasks" is refuted.

**Post-hoc observation, not a verdict.** The 64 exceptions are all linear threshold functions with integer weights in [−2, 2], e.g. f = 383 = [x₁ + x₂ + x₃ + 2x₄ ≤ 2]. At weight bound W = 1 such a function needs three neurons to emulate the weight 2, and every one of the 64 three-neuron functions of this kind absorbs (N₀ = 7,488 → N₁ = 9,456). Checked against the full set: absorbing = slice-with-gap (96) ⊔ weight-2 threshold functions needing three W = 1 neurons (64), with no overlap and no remainder. Because this law was found after looking at the data, it is pre-registered as a held-out test in Spike 313 (u = 2).
