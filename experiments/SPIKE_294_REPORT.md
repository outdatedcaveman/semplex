# Spike 294: is Theorem 4's inert-support bound true and tight? (follows Spikes 290–292, Theorem 3)

**Date:** 2026-12-27 · **Status:** pre-registered (no run yet) · **Follows:** P465–P468; Theorem 4 in `research/NETWORK_CODIMENSION.md`.

## Question

Theorem 4 (proved on paper, not yet registered) says that a [2, 1] threshold network with hidden weights in [−W, W] computing a non-constant f for every inert input leaves at most one neuron with large inert support. Precisely:
- (a) if the output reads one neuron only, that neuron has ‖b‖₁ ≤ mW − 1 (and b = 0 for W = 1, by the carrier lemma);
- (b) always, min(|supp b₁|, |supp b₂|) ≤ 2mW − 1.

This closes the w* = 1 upper bound (rate exactly 1 at every W). A proof can be wrong. This spike tests both structural statements exhaustively where they are not vacuous (u > bound), and asks whether bound (b) is attained.

## Setup

- **Neurons.** All h = [a·x + b·y ≥ t] with a ∈ [−W, W]^m, b ∈ [−W, W]^u, t ∈ [−nW, nW + 1] (n = m + u). This set is closed under negation with the same supports.
- **Tables.** Neuron truth tables over the 2^n rows. For each distinct table, record the maximum |supp b| and maximum ‖b‖₁ over the parameter tuples realising it. The worst network for (b) uses those maxima.
- **(a) check.** Every table that is a lift of a non-constant f (independent of y): max ‖b‖₁ ≤ mW − 1, and 0 at W = 1.
- **(b) check.** Over all ordered pairs of tables (T₁, T₂), including T₁ = T₂, whose AND is a lift of a non-constant f, compute M = max min(maxsupp T₁, maxsupp T₂).
  - By negation closure, AND covers every two-input output gate, because OR and literal negations reduce to AND.
  - Projections are covered by (a); their min-support is at most the projected neuron's support.
- **Configurations.**
  - A: W = 1, m = 1, u = 1…8 (bound (b) = 1);
  - B: W = 1, m = 2, u = 1…6 (bound 3);
  - C: W = 2, m = 1, u = 1…5 (bound 3).
  - A configuration taking over 30 min at some u is cut at the largest completed u; the cut is recorded.
- **Script.** `python -m experiments.spike294 run` → `experiments/results/spike294.json`.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H294.1 | Theorem 4(b): min inert support ≤ 2mW − 1 | M ≤ 2mW − 1 in every configuration and u | any valid pair with min support ≥ 2mW |
| H294.2 | Theorem 4(a) / carrier: a lifted non-constant neuron has ‖b‖₁ ≤ mW − 1 (0 at W = 1) | no violation anywhere | any violation |
| H294.3 | Bound (b) is tight beyond the single-neuron bound | at the largest u of configuration B, M = 3 (= 2mW − 1) | M ≤ 1 (= mW − 1) there |

H294.3 between (M = 2) is NEITHER.

**What a verdict means.**
- **H294.1 or H294.2 broken:** the paper proof has an error. Theorem 4 is withdrawn until it is repaired.
- **H294.3 held:** the two-neuron interaction (the "union" case of the proof) is real, and the constant 2mW − 1 cannot be improved to mW − 1.
- **H294.3 broken:** a sharper theorem holds.

## Results

(none yet)
