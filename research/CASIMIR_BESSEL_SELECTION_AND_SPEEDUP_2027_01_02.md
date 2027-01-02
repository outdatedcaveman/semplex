# Exact Coarea–Bessel Path-Norm Entropy & Casimir–Riemannian Speedup

**Date:** 2027-01-02 · **Branch:** `gemini/casimir-bessel-selection-and-speedup` · **Repro:** `python -m cerp.audits.casimir_bessel_theory_jan02a`, `python -m cerp.audits.casimir_followup_saddle_jan02a`, `pytest tests/test_casimir_bessel_jan02a.py -q`

## Summary

We attack two linked questions in deep-learning theory and optimization efficiency:

1. **Why do single-margin laws for selection sharpness $\beta(W, \mathrm{opt})$ fail across width and optimizers (Semplex U1 / Spikes 375–378)?**
   We derive the exact Coarea–Bessel path-norm prior density (verified to machine precision against SciPy and an independent Schläfli integral) and test two natural hypotheses on Boolean $n=4$ ReLU/tanh ensembles. **Both naive hypotheses are cleanly refuted**: switching $\mathrm{PN}_2 \to \mathrm{PN}_1$ does not collapse the optimizer gap or improve Adam's $R^2$, and the static Gaussian/Coarea–Bessel prior shifts entropy *opposite* to training dynamics as width grows ($4.03 \to 4.55$ nats vs $2.27 \to 1.18$ nats). The observed width sharpening is **dynamical dominant-mode concentration** (`top3_mass`: $56.8\% \to 96.0\%$), not a static parameter-volume Boltzmann weight.
2. **Can exact bilinear symmetry eliminate saddle-escape slowdown with minimal optimizer memory?**
   We derive the exact $\rho$-weighted Casimir invariant $c_j = a_j^2 - \rho\|w_j\|_2^2$, closed-form `arsinh` escape time, phase coordinate $\mathcal{R}_j \in (0,1)$, and angular speed law (all SymPy-exact and RK4-verified to $\le 10^{-10}$–$10^{-15}$). Using this symmetry, we introduce **`CasimirGD`** (zero persistent state) and **`CasimirRMS`** ($O(W)$ state: 1 scalar per neuron, $26\times$–$34\times$ smaller than Adam on our testbeds). Across 5-seed interior-optimum sweeps on deep-saddle 2-parity and low-rank teacher–student regression ($\alpha_{\text{init}} \in \{10^{-3}, 10^{-4}\}$), **`CasimirRMS` beats Adam by up to $1.60\times$ in steps, $4.3\times$ lower step variance, $1.31\times$ wall-clock, $15\%$ lower test MSE, $11.5\times$ smaller Casimir drift, and $34\times$ smaller optimizer state**, while both tie vanilla GD on the pure convex ridge negative control.

## Prior Art Credited

- **Du, Hu, Lee (2018):** balancedness conservation law ($\rho = 1$ case).
- **Arora, Cohen, Hazan (2018):** implicit acceleration in overparameterized linear networks.
- **Woodworth et al. (2020):** `arsinh` kernel-vs-rich interpolation formula for diagonal linear nets.
- **Neyshabur, Salakhutdinov, Srebro (2015):** `Path-SGD` diagonal path-norm preconditioner (contrasted directly: breaks $c_j$).
- **Yang & Hu (2021):** $\mu\text{P}$ maximal-update scaling.
- **Renormalized Entropy from Symmetries (`arXiv:2611.27889`):** non-compact scaling entropy requiring regularization $\lambda > 0$.

---

## 1. Exact Theorems (SymPy-Exact + Independent Numerical Oracles)

### Theorem 1 — Hyperbolic Coarea–Bessel Path-Norm Density

For a homogeneous unit $(a_j, w_j) \in (\mathbb{R}\setminus\{0\}) \times (\mathbb{R}^d\setminus\{0\})$, change variables to
$|a_j| = \sqrt{p_j}\,e^{u_j}$, $\|w_j\|_2 = \sqrt{p_j}\,e^{-u_j}$, $\hat w_j \in S^{d-1}$.

- **Exact Jacobian:** $\det J = -1$ (SymPy exact; finite-difference max err $2.79\times 10^{-10}$).
- **Exact volume splitting:** $da_j\,d^d w_j = p_j^{(d-1)/2} e^{-(d-1)u_j}\,dp_j\,du_j\,d\Omega_{d-1}$.
- **Exact marginal under isotropic Gaussian prior** $a_j \sim \mathcal{N}(0,\sigma_a^2)$, $w_j \sim \mathcal{N}(0,\sigma_w^2 I_d)$ with $\nu = (d-1)/2$, $z_j = p_j/(\sigma_a\sigma_w)$:
  $$\int_{-\infty}^{\infty} e^{-z_j\cosh(2v) - (d-1)v}\,dv = K_{(d-1)/2}(z_j), \qquad P(p_j) \propto \left(\frac{\sigma_a}{\sigma_w}\right)^{-\nu} p_j^{\nu} K_{\nu}(z_j).$$
- **Verification:** max relative error vs `scipy.special.kv` across 24 $(d, z)$ pairs is **$2.41\times 10^{-16}$**; vs independent Schläfli integral $\int_0^\infty e^{-z\cosh t}\cosh(\nu t)\,dt$ is **$2.73\times 10^{-16}$**.
- **Exact phase transition:** For $d \ge 2$, $z^\nu K_\nu(z) \to \frac{1}{2}\Gamma(\nu)2^\nu > 0$ as $z \to 0^+$ (flat dead-unit density; verified to $2.5\times 10^{-7}$–$1.0\times 10^{-3}$ at $z=10^{-3}$), while $K_\nu(z) \sim \sqrt{\pi/(2z)}\,e^{-z}$ gives a $\mathrm{Gamma}(d/2, \sigma_a\sigma_w)$ active-unit tail.

### Theorem 2 — $\rho$-Casimir Conservation, `arsinh` Escape Time & Phase Coordinate

Under gradient flow $\dot a_j = -\eta_a \partial_{a_j} L$, $\dot w_j = -\eta_w \partial_{w_j} L$ with $\rho = \eta_a/\eta_w$ and 1-homogeneous activation ($a_j\partial_{a_j}L = w_j\cdot\partial_{w_j}L = p_j g_{p_j}$):

1. **Exact invariant:** $c_j := a_j^2 - \rho\|w_j\|_2^2$ satisfies $\dot c_j = 0$ (SymPy exact; RK4 max drift **$9.55\times 10^{-15}$**).
2. **Exact radial ODE:** $\dot p_j = -\eta_w\sqrt{c_j^2 + 4\rho p_j^2}\,g_{p_j}$.
3. **Closed-form escape time** (constant $g_p = -g_0 < 0$):
   $$T(c,\rho; p_0\to p^*) = \frac{1}{2\eta_w g_0\sqrt{\rho}}\!\left[\operatorname{arsinh}\!\left(\frac{2\sqrt{\rho}\,p^*}{|c|}\right) - \operatorname{arsinh}\!\left(\frac{2\sqrt{\rho}\,p_0}{|c|}\right)\right],$$
   reducing to $T_{\text{bal}} = \frac{1}{2\eta_w g_0\sqrt{\rho}}\ln(p^*/p_0)$ at $c=0$ vs $O(1)$ for $|c|>0$ (SymPy antiderivative `diff_err = 0`; RK4 max $p^*$ rel err **$1.21\times 10^{-10}$**).
4. **Exact angular-vs-radial phase coordinate:**
   $\mathcal{R}_j(t) := \frac{a_j^2}{a_j^2 + \rho\|w_j\|_2^2} = \frac{1}{2}\!\left(1 + \frac{c_j}{\sqrt{c_j^2 + 4\rho p_j^2}}\right)$ (RK4 max err **$4.16\times 10^{-15}$**), with angular speed $\|\dot{\hat w}_j\|/\|g_\perp\| = \sqrt{\eta_w\eta_a}\sqrt{\mathcal{R}_j/(1-\mathcal{R}_j)}$ (verified rel err **$2.04\times 10^{-14}$**). This separates the lazy NTK trap ($c_j < 0 \Rightarrow \mathcal{R}_j \to 0$, frozen direction) from feature-rich escape ($c_j \ge 0$).

### Theorem 3 — Casimir-Preserving Saddle Elimination (`CasimirGD` & `CasimirRMS`)

With $s_j = a_j^2 + \rho\|w_j\|_2^2$, preconditioning $(g_{a_j}, g_{w_j})$ jointly by the scalar radial factor
$$m_j(\tau) = \min\!\left(m_{\max},\; \frac{\sqrt{\tau^2 + s_j^2}}{s_j + \epsilon}\right)$$
(a) **preserves $c_j$ identically** in continuous flow ($\dot c_j = 0$, unlike diagonal `Path-SGD` which drifts $0.045$–$0.104$ on the same ODE test and $13.6$–$179.5$ in discrete runs), (b) gives constant $O(1)$ escape speed for $s_j \ll \tau$ (`t_casimir_gd = 1.027 → 1.045` across $p_0 = 10^{-2} \to 10^{-5}$, **`5.51×` speedup** over GD's `2.30 → 5.76`), and (c) smoothly reduces to exact GD for $s_j \gg \tau$.

`CasimirRMS` adds a single running RMS scalar per hidden unit ($O(W)$ state total vs Adam's $2W(d+1)$).

---

## 2. Empirical Tests on Parked Semplex U1 / Spikes 375–378 (Honest Refutations)

1. **Optimizer dual-norm swap ($\mathrm{PN}_2 \to \mathrm{PN}_1$) REFUTED (`W=16`, 5 seeds × 240 ReLU nets on Boolean $n=4$):**
   - `GD`: $\beta_{\mathrm{PN}_2} = 16.87$ ($R^2=0.753$) vs $\beta_{\mathrm{PN}_1} = 5.73$ ($R^2=0.587$) — $\mathrm{PN}_2$ wins by $+0.166\,R^2$.
   - `Adam`: $\beta_{\mathrm{PN}_2} = 11.41$ ($R^2=0.501$) vs $\beta_{\mathrm{PN}_1} = 2.79$ ($R^2=0.379$) — $\mathrm{PN}_2$ still wins by $+0.123\,R^2$.
   - `SignGD`: flat/noisy on both ($\beta_{\mathrm{PN}_2} = -0.39, R^2=0.092$; $\beta_{\mathrm{PN}_1} = -0.20, R^2=0.105$).
   - Cross-optimizer CV *worsens*: $0.193$ ($\mathrm{PN}_2$) $\to 0.345$ ($\mathrm{PN}_1$) $\to 0.716$ (dual).
   - **Self-median sign flip:** using per-run median path norm flips $\beta$ negative for all 3 optimizers (`-5.67, -10.35, -0.47`) — excess-norm inflation confounds empirical norms.
2. **Static Coarea–Bessel prior moves OPPOSITE to training dynamics with width $W \in \{4, 8, 16, 32\}$:**
   - Static Gaussian/Bessel prior MC (`20k`/width, matched output scale): entropy **rises** $4.03 \to 4.38 \to 4.49 \to 4.55$ nats; $\beta_{\text{prior}}$ **falls** $2.11 \to 1.33 \to 1.41 \to 1.17$.
   - Trained ReLU (Adam, 5 seeds × 200 nets): entropy **collapses** $2.27 \to 1.93 \to 1.41 \to 1.18$ nats; unique functions halve ($19 \to 21 \to 12 \to 8$); `dominant_mode_frac` surges $0.234 \to 0.430$; `top3_mass` surges **$56.8\% \to 96.0\%$**.
   - Trained `tanh` (same setup): **100% single-mode collapse** (`n_unique = 1`, entropy $0.0$) at every width $W=4..32$.
   - **Takeaway for U1:** Static volume integrals cannot explain $\beta(W, \mathrm{opt})$; width sharpening reflects dynamical concentration onto a few low-complexity modes.

---

## 3. 5-Seed Interior-Optimum Benchmark (`results_casimir_ceiling_check_jan02a.json`)

Every optimizer tuned on separate `tune_seed=999` over wide grids with **0/24 ceiling hits** (`hit_grid_ceiling = false` for all rows). Evaluated on 5 held-out seeds `[11, 23, 37, 53, 71]`.

| Task | `GD` (`lr=1.0`, best unstable) | `GD` (`lr=0.5`, stable `1.0` hit) | `μP-GD` | `Path-SGD` | `Adam` | **`CasimirGD`** | **`CasimirRMS`** |
|---|---|---|---|---|---|---|---|
| State floats (2-parity / TS) | `0` | `0` | `0` | `0` | `832` / `1088` | **`0`** | **`32`** ($26\times$–$34\times$ less) |
| 2-parity ($\alpha=10^{-3}$) steps | `149.4±275` (`0.8` hit) | `20.0±1.1` | `14.0±1.5` | `6.4±0.5` | `6.6±0.5` | **`6.0±0.0`** | **`6.6±0.5`** |
| 2-parity ($\alpha=10^{-4}$) steps | `151.4±274` (`0.8` hit) | — | `16.4±1.4` | `10.0±1.1` | `6.6±0.5` | **`6.0±0.0`** | **`7.6±0.5`** (`te_mse=0.081`) |
| Teacher–student ($\alpha=10^{-3}$) steps / ms | `290.2±335` (`0.6` hit) | `15.6±2.9` / `8.29` | `564.2±272` (`0.2`) | `34.4±25.8` / `29.8` | `13.0±2.3` / `6.85` | **`8.6±2.3` / `5.10`** | **`7.8±2.5` / `5.30`** |
| Teacher–student ($\alpha=10^{-4}$) steps / ms | `205.2±268` (`0.8` hit) | — | `425.4±336` (`0.4`) | `36.8±20.1` / `21.1` | `12.8±2.9` / `5.61` | **`10.2±4.4` / `3.51`** | **`8.0±0.6` / `4.28`** (`te_mse=0.053`) |
| TS ($\alpha=10^{-4}$) Casimir drift | `0.125` | — | `0.814` | `16.096` | `1.543` | `0.929` | **`0.134`** ($11.5\times$ tighter vs Adam) |

- **Negative control (Task D, pure convex ridge, no bilinear saddle):** `CasimirGD` ties `GD` (`4.8` vs `5.6` steps, `0.0257` vs `0.0252` test MSE); `CasimirRMS`/`CasimirAdam` reduce to Adam (`25.2` vs `25.2` steps).
- **Initial `Task A` 3-parity (`alpha=0.05, n_tr=160`)** (saved in `results_casimir_bessel_jan02a.json`): all optimizers overfit (`test_mse = 1.82–1.96`), noted honestly as a memorization-regime run superseded for generalization claims by the `n_tr=320` 2-parity and teacher–student sweeps above.

## Scope, Limitations & Next Tests

- **Verified scope:** 2-layer bias-free ReLU MLPs (`d=12..16, W=32`, CPU NumPy).
- **Discrete vs continuous invariant:** exact $\dot c_j = 0$ holds in continuous flow (verified to $9.55\times 10^{-15}$); large discrete steps incur $O(\eta^2)$ drift (still $11.5\times$–$120\times$ smaller than Adam/Path-SGD for `CasimirRMS`).

---

## 4. Round `2027-01-02b` — Scaling to Deep Residual MLP & Small Causal Transformer

**Prior Art Credited (from KG + literature):**
- **`Adam-mini`** (Zhang et al. 2024): neuron/head-wise `v` + full `m` (`~1P` state, `2×` compression vs `AdamW`).
- **`Lion`** (Chen et al. 2023): evolved sign momentum (`1P` state).
- **`Muon`** (Jordan 2024) & **`NorMuon`**: Newton–Schulz orthogonalized momentum (`1P` state).
- **`Pion`** (`spherelab.ai/pion/`): iso-spectral orthogonal equivalence optimization.
- **Our distinction:** `CasimirRMS` replaces **both `m` and `v`** with 1 joint bilinear Casimir-coupled scalar per unit (`86×`–`90.5×` compression vs `AdamW`, `44×`–`47×` vs `Adam-mini`), while `CasimirMuon` applies the Casimir radial metric directly to Muon's orthogonalized bilinear updates.

### 4A. Small Causal Transformer (`2L, d=24, d_ff=48`, copy-shift algorithmic task, `5` seeds, `0/7` ceiling hits)

| Optimizer | State floats (vs `AdamW`) | `lr` | Steps to target | Wall-clock `ms` | `val_loss` | `val_ppl` |
|---|---|---|---|---|---|---|
| `SGD+Mom` | `9,816` (`2.0×` less) | `0.40` | `49.4±10.4` | `4167.9` | `0.972` | `2.65` |
| `AdamW` | `19,632` (`1.0×`) | `0.01` | `24.2±1.5` | `1214.8` | `1.275` | `3.61` |
| `Adam-mini` | `10,177` (`1.9×` less) | `0.01` | `26.0±1.5` | `1673.5` | `1.229` | `3.43` |
| `Lion` | `9,816` (`2.0×` less) | `0.01` | `25.4±2.1` | `2055.8` | `1.120` | `3.08` |
| `Muon` | `9,816` (`2.0×` less) | `0.64` | `14.8±0.7` | `983.7` | `1.090` | `2.99` |
| **`CasimirMuon`** | **`9,816` (`2.0×` less)** | `0.32` | **`13.2±0.7`** (`1.83×` vs AdamW, `1.12×` vs Muon) | **`955.6`** (fastest) | `1.104` | `3.02` |
| **`CasimirRMS`** | **`217` (`90.5×` less)** | `0.16` | `94.4±3.2` | `5237.6` | `1.109` | **`3.07`** (beats AdamW/Adam-mini/Lion) |

### 4B. 3-Block Deep Residual ReLU MLP (`d=24, d_ff=48`, `5` seeds, `0/7` ceiling hits)

- **`CasimirMuon`** beats **`Muon`** on steps (`21.4±1.5` vs `27.2±1.9`, **`1.27×`**) and wall-clock (`274.0` vs `316.3 ms`, **`1.15×`**); `Muon` at higher `lr=0.32` achieves lower `test_mse` (`0.2592` vs `0.3360`).
- **`CasimirRMS`** uses **`172` state floats** (**`86.0×` smaller than `AdamW`'s `14,784`**, **`44.4×` smaller than `Adam-mini`'s `7,636`**) and reaches the **lowest `test_mse` of all 7 optimizers (`0.2269` vs `AdamW` `0.3679`, `-38.3%` error)** with `c_drift = 0.0088` (**`29×` tighter than `AdamW`**), trading steps (`108.4` vs `20.4`) for zero momentum buffer.

---

## 5. Dynamical U1 Sweep (`W ∈ {4,8,16,32,64}` × `{ReLU, tanh, GELU}` × `{GD, Adam, SignGD}`, 45 Cells)

- **Empirical NTK alignment surges toward `1.0` with width (`relu_r_ntk_cos_vs_lnW = +0.872`):** ReLU/GD `0.73 → 0.99`, ReLU/Adam `0.71 → 0.93`, GELU/GD `0.65 → 0.98`, GELU/Adam `0.62 → 0.92`.
- **Function entropy collapses tightly with NTK alignment (`relu_r_entropy_vs_ntk_cos = -0.785`):** ReLU/GD `2.22 → 1.27`, ReLU/Adam `2.02 → 0.98`, GELU/Adam `3.32 → 1.07 nats`; `dominant_mode_frac` correlates **`+0.708`** with `ln W`.
- **`tanh` collapses `100%` to `1` unique mode** across every width (`W=4..64`) and optimizer (`GD`/`Adam`/`SignGD`), even while `ntk_cos` varies `0.40 → 0.99`.
- **Why scalar `β_PN2` fails:** across all 30 valid-`β` cells, linear correlations with `ln W`, `dominant_mode_frac`, `entropy_nats`, and `ntk_cos` are all weak (`|r| ≤ 0.14`). **Recommendation for U1:** replace single-scalar `β` fits with direct dynamical order parameters `(entropy_nats, dominant_mode_frac, ntk_cos)`.

---

## 6. Lean 4.12.0 Kernel-Checked Algebraic Proofs (`proofs/lean/CasimirBessel.lean`)

Pure Lean 4 core library (zero Mathlib, zero `sorry`, zero custom axioms) covering every commutative ring `CRing α`:
`coarea_jacobian_det`, `coarea_product_preserved`, `casimir_conservation_deriv`, `radial_ode_deriv`, `casimir_radial_identity`, `phase_coordinate_numerators`, `arsinh_curve_solves_squared_radial_ode`, and `path_sgd_breaks_casimir_witness` (concrete `Int` counterexample: joint scaling gives `0`, diagonal Path-SGD gives `-12 ≠ 0`).

*Audit log:* `proofs/lean/CASIMIR_BESSEL_CHECK_LOG.txt`.

## Remaining Open Work

- GPU-scale pretraining validation of `CasimirMuon` and `CasimirRMS` (e.g., 10M–100M parameter Transformer on Colab once active peer jobs clear) and testing `CasimirMuon` + `Adam-mini`-style hybrid scaling.
- Full analytic `R` / MeasureTheory formalization of the Bessel integral identity (beyond the algebraic/differential core in `CasimirBessel.lean`).

