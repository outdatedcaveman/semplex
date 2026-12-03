# Semplex Theoretical & Experimental Direction Forward (2026-12-02)

> **Baseline:** Spikes 99–104, `PR #12` / `#13` / `#14` / `#15` / `#16` (`455e7c0`), `cerp.gram_nulls`, `cerp.readback_audit`, `cerp.proof_dissimilarity`, and Work Order `G-B` (`cerp.claim_dominator_graph`).  
> **Program Goal:** A theory of why trained networks generalize that **predicts** (`E1`), **explains** (`E2`), **scales** (`E3`), and is **certified** (`E4`); plus a verified compiler that makes its predictions computable.

---

## 1. What Recent Findings Changed (The Empirical Ground)

Five decisive results narrowed the search space across November–December 2026:

1. **Identity degeneracy on state-centroid Grams (`P224` / Spike 100 / WP-1 audit):** Centered random Grams already reach cosine `~0.74` (`p95 ~0.82`) against `W_c + W_o`, and constructed automaton candidates aligned `0.83–0.94` with the isotropic state identity `P_perp` (`N5` in `cerp.gram_nulls`). State-activation Grams alone cannot isolate `W_c + W_o`.
2. **Real-data predictor resolution & zero-temperature margin law (`Spike 101` P225 + `Spike 104`):** Graded consensus over 20 sampled minimal circuits beat the kernel on `4/6` real 6-bit tasks (`A2`), but failed on `breast_cancer` (`0.8343` vs kernel `0.8764`) and `diabetes`. **Spike 104 (`H104.1`–`H104.2` HELD)** shows why `breast_cancer` failed: when minimal circuits have `cost == 1`, unweighted SAT sampling mixes low-margin hyperplanes, whereas exact L2 **max-margin linear separation** on `care` cells raises net agreement on `breast_cancer` from `0.8343` to **`0.9536`** (`+0.0771` above kernel; balanced accuracy `0.5604 -> 0.7937`) and wins **`5/6`** datasets (`mean agree = 0.8859` vs kernel `0.8461`).
3. **Finite-temperature Langevin entropy refuted in the training regime (`Spike 102` P226):** Adding Langevin noise against `arXiv:2611.27889` weakened the Occam pull (`0.890 -> 0.866`) and kept median active ReLU units at `6/8`. Thus **`A3`'s Occam pull is a zero-temperature dynamical/margin phenomenon**, not equilibrium parameter-symmetry volume.
4. **Raw epiplexity alone does not sort dataset margins (`Spike 103A`):** Neither CV decision-tree epiplexity nor raw cell noise sorted `d_graded_kernel` across all 6 datasets cleanly, pointing instead to margin structure (`Spike 104`) and continuous label noise (`A8`: `diabetes` has `sep = 0.03` and `raw_H = 0.6609`).
5. **Readout-Jacobian & Spectral Ghost survive strict null testing (`Spike 103B`):** Switching from state Grams $G_h$ to **readout-Jacobian Grams** $G_J$ cuts `P_perp` (`N5`) alignment by **`-0.3820`** (`0.7506 -> 0.3686`, `H103B.1` HELD), while Spectral Ghost $K_{\text{PMI}}$ matches smoothed `G(lam0)` (`0.6279`) significantly above `N1` ($p = 0.0160$) and `N6` ($p = 0.0307$, `H103B.3` HELD).

---

## 2. Three-Pillar Strategy to Complete Semplex

### Pillar 1 — Zero-Temperature Margin-Weighted Circuit Law (`E1`/`E2`: Gaps `A3`, `A4`, `A8`, `A9`)
- **Hypothesis shift:** Replace the refuted finite-$T$ thermodynamic ansatz (`Spike 102`) and unweighted uniform SAT circuit counting (`Spike 101`) with a **two-factor zero-temperature selection law**:
  $$\text{Pr}[\text{net learns } C] \propto \mathbf{1}[\text{cost}(C) = \text{cost}^*_{\text{care}}] \cdot \exp\!\big(\alpha \cdot \gamma_{\text{eff}}(C) - \beta_{\text{noise}} \cdot \text{slack}\big)$$
  where minimal circuits are weighted by their normalized L2 feature-space / hidden-layer margin $\gamma_{\text{eff}}(C)$ (generalizing `Spike 104` from `cost = 1` hyperplanes to multi-unit depth-2 circuits via linear-SVM / max-margin readout weights on compiled hidden features!).
- **Immediate test sequence:**
  1. Generalize `Spike 104` to `cost >= 2` circuits (fit max-margin L2 linear separator over the compiled OR/AND penultimate threshold activations on `wine`, `digits`, `pima`, and `diabetes`) and test `A4` (`q(x)` MAE `<= 0.10` across `n = 8, 10`).
  2. Link **early-stopped / weight-decayed margin regularization (`A8`)** and **partially canonical axes (`2611.26920`, `A9`)** so `A8` predicts why unregularized interpolation shifts noisy `diabetes` toward the kernel while tuned weight decay recovers circuit consensus.

### Pillar 2 — Readout-Aware Operators & Out-of-Equilibrium Scaling (`E2`/`E3`: Gaps `A6`, `A11`, `A12`)
- **Action-side observables (`Spike 103B` follow-up):** Do not test raw state Grams $G_h$ alone against `W_c + W_o` (`P224`). Evaluate **joint readout-Jacobian + trajectory-distillation observables** (pairing `G_J` and finite-horizon Markov transfer quotients with multi-step predictive/distillation loss per `arXiv:2611.30325v2` so past-state sensitivity $W_c$ directly affects next-step output gradients).
- **Scale & Width (`A6` / `B2`):** Combine `training-law-finder` style pre-registered trajectory discovery with `Spike 48`/`Spike 104` margin-weighted consensus at `n = 8, 10` and `width >= 32`.

### Pillar 3 — Certified Core & Dominator Integrity (`E4`: Gaps `B3`, `C1`, `C3`, Work Order `G-B`)
- **Structural proof hygiene (`cerp.claim_dominator_graph` + `cerp.proof_dissimilarity`):**
  - Live `G-B` audit indexes **`3,810` Lean declarations**, **`15,793` dependency edges**, **`296` ledger nodes**, and **`4,019` dominator-tree nodes**, pinning exact blast-radius sets (e.g., `blast_radius(spike:14) = 10` claims/gaps) and top Lean choke points (`Bounds.lean:T` blast `1,436`, `ContextualCoalgebraicRing.lean:evolve` blast `661`).
  - Next formal milestones: close the scalar-structure/measurability bridge in `C1` (`P069` Gaussian init invariance), extend `Bounds.lean` minimality certificates (`B3`, incorporating parity/read-once lower bounds), and enforce zero broken anchors via `cerp.readback_audit`.
