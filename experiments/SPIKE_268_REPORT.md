# Spike 268: 16-bit alignment with energy-defined families (follows Spike 267)

**Date:** 2026-12-19 · **Status:** pre-registered (this commit, before any pool generation, energy estimate or training) · **Follows:**
- Spike 267 (P406, BROKEN): families labelled by intuitive "locality" reversed the prediction. A 3-position threshold is cheap under both energies.
- Spike 265 (P405, HELD): families defined by the two energies themselves gave an interaction of 0.43 at n = 4.

**Question:** at n = 16, does the alignment principle hold when families are defined by computed learner energies rather than by surface features?

## Energies

At n = 16, the completions of 200 training strings cannot be enumerated, so Spike 265's unique-minimum definition is not available. Instead, each candidate truth f gets two absolute energies:
- **Transformer energy:** total influence I(f) = Σᵢ P[f(x) ≠ f(x ⊕ eᵢ)], computed exactly over all 65,536 strings. This is the average sensitivity, which equals 2^{1−n} × total variation on the cube (P357, P384), and Σ_S |S| f̂(S)² in Fourier terms.
- **MLP energy:** a path-norm estimate PN(f). A tanh MLP (width 64, the learner's own dictionary) is fitted to f's full truth table: minibatches of 4,096 strings, logistic loss + 10⁻³ · Σⱼ |aⱼ| (‖wⱼ‖₁ + |bⱼ|), Adam 10⁻², 3,000 steps, torch seed 26_801. PN is the penalty term at the end. Candidates whose fit has full-table accuracy below 0.99 are excluded.

The two energies are correlated (simple functions are cheap under both). Families are therefore defined by the **residual** r(f) = log PN(f) − (a · log I(f) + b), with a and b fitted by least squares over the valid pool:
- **LOCAL (transformer-aligned):** the 20 candidates with the largest r. The path norm is much higher than the sensitivity predicts.
- **CIRCUIT (MLP-aligned):** the 20 candidates with the smallest r.

## Pool

There are 8 generators with up to 40 candidates each (numpy seed 26_800). Positive rate is kept within [0.2, 0.8], and duplicate truth tables are dropped.
- **junta:** a random truth table on k ∈ {2,…,5} spread positions.
- **cjunta:** the same on contiguous positions.
- **thr:** a threshold on m ∈ {3, 5, 8, 16} positions with weights in ±{1, 2}.
- **thr2:** AND or OR of two 3-position thresholds.
- **count:** the count of a pattern (|p| ∈ {2, 3}) is at least k ∈ {1, 2, 3}.
- **parity:** parity of 2–3 positions, spread or contiguous.
- **window:** OR or AND over all windows of a random 3-bit function.
- **tree:** a depth-3 decision tree.

Which kinds land in which family is decided by the energies alone. Spike 267's two families are both in the pool.

## Learners and data

- **Data:** for each selected task, 200 training strings and 1,000 disjoint test strings (numpy seed 26_803).
- **Learners:** Spike 267's recipes unchanged, 3 seeds per task.
  - MLP: tanh width 64, Adam 10⁻², 2,000 steps (numpy seed 26_804).
  - Transformer: 16 tokens, d 32, 2 layers, Adam 3·10⁻³, 1,500 steps (torch seed 26_805).
- **Measure:** test accuracy over the runs that fit (training accuracy ≥ 0.99).

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H268.1 | Alignment interaction | [acc_TF − acc_MLP](LOCAL) − [acc_TF − acc_MLP](CIRCUIT) ≥ 0.10 | ≤ 0 |
| H268.2 | Each architecture wins its own family | acc_TF − acc_MLP ≥ 0.03 on LOCAL **and** acc_MLP − acc_TF ≥ 0.03 on CIRCUIT | Either sign is reversed |
| H268.3 | The residual predicts the per-task advantage | Spearman ρ(r, acc_TF − acc_MLP) over the 40 tasks ≥ 0.30 | ≤ 0 |

Anything between the bounds is NEITHER.

**Guard:** if either learner fits fewer than 80% of runs, all verdicts are NO VERDICT.

**Caveats, stated in advance:**
- PN is an estimate from one penalised fit, not a certified minimum.
- I(f) is the absolute sensitivity of the truth, not its rank among the interpolants of the training data.
- A broken result would say either that these absolute proxies are not the selection energies at n = 16, or that alignment fails there. The design cannot separate those two readings.
