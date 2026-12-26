# Spike 235: Does a transformer's own representation cost explain its completions? (margin-flow theory, prediction 2)

**Date:** 2026-12-12 · **Status:** pre-registered (this commit, before any run) · **Follows:**
- Spikes 228 and 230 (P357, P360): every hand-made smoothness cost leaves the transformer law at 1.17 nats/run above uniform, against 1.77 for MLPs under the path norm.

**Theory:** `research/MARGIN_FLOW_THEORY.md`. The energy of any architecture is its representation cost R_A(g), the minimum squared parameter norm with which it computes g. For two-layer MLPs that equals 2·PN. For transformers there is no closed form, so it is measured.

## Measurement of R_A(g)

- **Candidates.** For each of the first 100 tasks of Spike 139 and each of its 16 candidate completions g (from Spike 210's rows), one model is trained on **all 16 inputs labelled by g**.
- **Objective.** Logistic loss + λ‖θ‖² with λ = 10⁻³, Adam, 2,000 steps (transformer lr 3·10⁻³; MLP lr 10⁻²).
- **Init.** One init per task, shared by its 16 candidates (torch seed 23_500), so that differences between candidates are not init noise.
- **Cost.** R(g) = ‖θ‖² at the end, if g is computed exactly. If it is not, R(g) = 1.5 × the largest fitted R in that task.
- **Two architectures:**
  - **R_TF:** Spike 228's transformer (2 layers, d 32, single head, FF 64 tanh, pre-norm, mean pool).
  - **R_MLP:** a width-32 tanh MLP with biases, the calibration, where theory says R ∝ PN.
- **Caveat stated in advance.** Layer norm makes parts of the transformer scale-invariant, so R_TF is an operational proxy. That is why the MLP calibration (H235.3) is part of the test.

## Completions to explain

- The transformer completions of Spike 228 (500 fitted runs).
- Spike 139's MLP completions on the same tasks.
- Laws are one-parameter exp(−β·R), with held-out ll per run on an even/odd split (Spike 210).
- Baselines: L_TV and L_MS from Spike 230, and PN.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H235.1 | The transformer's own representation cost beats hand-made smoothness on transformer completions | ll(R_TF) − ll(L_MS) ≥ 0.10 | ll(R_TF) ≤ ll(L_TV) |
| H235.2 | Dissociation by representation cost | transformers: ll(R_TF) − ll(R_MLP) ≥ 0.10 **and** MLPs: ll(R_MLP) − ll(R_TF) ≥ 0.10 | either difference ≤ 0 |
| H235.3 | Calibration: the measurement recovers the MLP law | ll(R_MLP) on MLP completions ≥ ll(PN) − 0.15 | < ll(PN) − 0.40 |

Anything between the bounds is NEITHER.

**Reported, without a verdict:** Spearman ρ(R_MLP, PN) over all candidates, and each law's gain over uniform.
