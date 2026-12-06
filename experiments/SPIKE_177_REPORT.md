# Spike 177: A prospective law for the Occam pull, with predictions committed before the nets are trained (gap A3), and the two-phase timing in four new cells (gap A5)

**Date:** 2026-12-06 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spikes 132–137 and 165 (P255–P261, P292: the local residual-correlation flow predicts trained nets at the seed ceiling) and Spike 43 (P152: kernel-first, then Occam). **Gaps:**
- **A3** (E2) closes when "a stated law that predicts the Occam-sides fraction or S(t) from measurable quantities, confirmed in a prospective test";
- **A5** (E2) closes when there are "two phases in ≥ 3 further cells".

## Why this test

Every earlier test of the flow compared it with nets that already existed. Gap A3 asks for a *prospective* law. This spike states numeric predictions of the **Occam-sides fraction** (P128) for four cells that have **never been trained**, computed from the flow alone, and **commits them to the repository before any net in these cells is trained**. The fraction is the share of held-out inputs where the net departs from its kernel and the minimal circuit sides with the net. Only after that commit are the nets trained and the predictions scored.

## Design

- **Cells** (new: width 16 was never trained in this programme for these tasks):
  - (n = 5, tanh), (n = 5, ReLU), (n = 6, tanh), (n = 6, ReLU);
  - width 16; the first 100 tasks of `spike36.tasks(n)` that have a minimum circuit.
- **Law (stated).** A trained net's held-out completion is the majority completion of the local residual-correlation flow (Spike 132's flow, with the cell's activation, n and width, 300 steps, 5 seeds). The predicted Occam-sides fraction is:
  - among held-out inputs where the flow majority differs from the kernel prediction (`spike36.kpred` with `spike36.ntk(n, act)`),
  - the share where the circuit majority (`occam_n{n}.json`, ties broken toward the kernel) agrees with the flow.
- **Stage 1, `predict`.** Writes `spike177_raw/predictions.json` (per cell and per task). **This file is committed before stage 2 runs**, and the commit hash is recorded in Results.
- **Stage 2, `nets`.**
  - AdamW with Spike 36's width scaling: lr 0.03·√(8/16), out-scale 0.5·√(8/16), wd 0.03; 3,000 steps; 10 seeds; seed 17,700 + 10n + [ReLU].
  - Output logits on all inputs are saved at steps {0, 1, 10, 100, 1,000, 3,000}.
- **Measures.**
  - The actual Occam-sides fraction, pooled over fitted nets, with the same definition applied to each net.
  - Per task: predicted vs actual fraction (tasks with ≥ 3 disagreement points).
  - **A5's S(t)** (Spike 43): on held-out inputs where the circuit majority and the kernel disagree, the share where sign(z_t − z_0) points toward the circuit's label. A cell is "two-phase" if S(1) ≤ 0.45 and S(3,000) − S(1) ≥ +0.15.

## Hypotheses and kill criteria

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H177.1 | The flow law predicts the Occam-sides fraction prospectively | \|predicted − actual\| ≤ 0.03 in ≥ 3 of 4 cells | ≥ 0.10 in ≥ 2 cells |
| H177.2 | …task by task | pooled Pearson r between per-task predicted and actual fractions ≥ 0.6 | ≤ 0.2 |
| H177.3 | Two phases (kernel first, then Occam) in further cells | two-phase in ≥ 3 of 4 cells | in ≤ 1 |

Anything else is *neither*.

**Pre-stated reading.**
- **H177.1–2 held:** A3's closing criterion is met. The Occam pull is predicted quantitatively, before training, by a stated dynamical law. A3 moves to CLOSED (E2).
- **H177.3 held:** A5 closes, with two phases in four further cells.

## Commands

```
python -m experiments.spike177 predict    # then commit spike177_raw/predictions.json
python -m experiments.spike177 nets
python -m experiments.spike177 analyse
```

## Results

(to be filled after the run)
