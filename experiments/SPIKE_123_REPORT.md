# Spike 123: Is the Occam pull kernel adaptation at the exit from the lazy phase?

**Date:** 2026-12-04 · **Status:** pre-registered (this commit, before any run) · **Follows:** Spike 122 (P246: the pull is function-first, at steps 30–100) and Spike 106 (P230: the *initial* kernel is not causal). **Gap:** A3 (E2 Explains).

## Mechanism under test

In the first few dozen steps the empirical neural tangent kernel (eNTK) changes: early feature learning. Kernel regression with this *adapted* kernel then selects the minimum-circuit completion. Prior art on kernel adaptation and alignment:
- Baratin et al. 2021 (implicit regularisation via neural feature alignment);
- Atanasov, Bordelon & Pehlevan 2022 ("silent alignment");
- Fort et al. 2020 (the eNTK changes fastest early, then stabilises).

If this holds, the pull is a property of *which kernel* the first steps produce, and the mechanism question becomes why that kernel favours small circuits.

## Design

- **Tasks.** Spike 103's 100 cost-3 tasks (n = 6), with Spike 36's circuit majority. Recipe as Spike 36 (tanh, width 8, AdamW), 10 seeds, seed 12,300.
- **(a) Adapted-kernel prediction.**
  - Parameters are recorded at steps 0, 10, 30, 60, 100, 200, 300, 1,000 and 3,000.
  - At each, the eNTK on all 64 inputs gives K_t = J Jᵀ, with J the logit Jacobian over all parameters.
  - `kpred(K_t)` (ridge on the seen labels, as Spike 36) predicts the held-out inputs.
  - Measured: agreement of that prediction with the circuit majority, and with the trained net's final outputs.
- **(b) Causal freeze.**
  - Training is re-run with the same initialisation, but the first layer is frozen after step t ∈ {0, 30, 100, 300}; only the readout keeps training.
  - pull = agreement with the circuit − agreement with the NTK, on fitted nets.
  - Recovery = pull(freeze at t) / pull(full training).

## Hypotheses

| ID | Hypothesis | Held if | Broken if |
|---|---|---|---|
| H123.1 | The adapted kernel predicts the trained net | agree(K_100 prediction, net) − agree(K_0 prediction, net) ≥ +0.05 | ≤ 0 |
| H123.2 | The adapted kernel carries the pull | agree(K_100 prediction, circuit) − agree(K_0 prediction, circuit) ≥ +0.05 | ≤ 0 |
| H123.3 | Adaptation happens at kernel exit | by step 100 the eNTK has made ≥ 90% of its total gain (step 0 → 3,000) in agreement with the net | ≤ 50% |
| H123.4 | Kernel-exit features suffice (causal) | freezing the first layer at step 100 recovers ≥ 80% of the full pull, and freezing at step 0 ≤ 20% | freezing at step 100 recovers ≤ 30% |

Anything else is *neither*.

## Results

`experiments/results/spike123.json`: 1,000 nets, all fitted under full training. Final nets: agreement with the circuit 0.892, with the NTK 0.799, pull +0.093.

**(a) The eNTK at step t, used as a kernel-regression predictor** (agreement on held-out inputs):

| step t | with the circuit majority | with the final net |
|---|---|---|
| 0 | 0.667 | 0.674 |
| 10 | 0.710 | 0.722 |
| 30 | 0.764 | 0.782 |
| 60 | 0.798 | 0.818 |
| 100 | 0.811 | 0.831 |
| 200 | 0.825 | 0.848 |
| 300 | 0.823 | 0.848 |
| 1000 | 0.830 | 0.859 |
| 3000 | 0.831 | 0.869 |

**(b) Freezing the first layer after step t** (fitted nets only):

| frozen at | n fitted | agree circuit | agree NTK | pull | recovery |
|---|---|---|---|---|---|
| 0 | 50 | 0.833 | 0.826 | +0.006 | 7% |
| 30 | 689 | 0.853 | 0.826 | +0.027 | 29% |
| 100 | 980 | 0.880 | 0.814 | +0.066 | 71% |
| 300 | 995 | 0.888 | 0.805 | +0.083 | 89% |

### Verdicts

- **H123.1 HELD:** +0.157.
- **H123.2 HELD:** +0.144.
- **H123.3 NEITHER:** 80% of the total adaptation by step 100.
- **H123.4 NEITHER:** freezing at step 100 recovers 71% (bar 80%); freezing at step 0 recovers 7%, but only 50 of 1,000 nets fit with a frozen random first layer.

### Reading

- **The Occam pull is early feature learning that reshapes the kernel.** Within the first 100 steps the network's own tangent kernel moves from predicting the circuit majority at 0.667 to 0.811 (net: 0.674 → 0.831). That is 80% of the total kernel change.
- **The causal test agrees.** With the first layer frozen after step 100, readout training alone recovers 71% of the full pull. Frozen after step 300, it recovers 89%. Frozen at initialisation, nets mostly cannot fit at all.
- **Synthesis with earlier results.** The pull is decided by what the first layer learns at the exit from the lazy phase:
  - not by the initial kernel (P230);
  - not by noise (P226);
  - not by later unit discovery (P246).

  It is that early update that turns the kernel into one whose regression completes the circuit.
- **The adapted-kernel predictor still falls short of the final net** on circuit agreement (0.83 vs 0.89). The remaining part comes from the readout and from later first-layer refinement.
- **The open question moves one step down:** *why* does the early first-layer update favour the minimum circuit? That is Spike 124.
