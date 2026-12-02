# Spike 103 Report: Literature Probes Under Null Calibration & Real-Data Epiplexity

> **Branch:** `gemini/spike-103-lit-tests` (cut from `origin/claude/practical-shannon-oqg60y` @ `985514e`)  
> **Primary sources:** `arXiv:2601.03220` (*From Entropy to Epiplexity*), `arXiv:2611.33304` (*PRH in Jacobian-Space*), `arXiv:2601.20154` (*Spectral Ghost in Representation Learning*), `arXiv:2611.31811` (*Proof Dissimilarity*), `arXiv:2605.22257` (*Symmetries for Formal Theorem Proving*).  
> **Status:** Pre-registered hypotheses & null protocol locked prior to running `python -m experiments.spike103_lit_probes`.

---

## Pre-Registered Hypotheses & Analysis Protocol

### Part 103A — Bounded-Observer Epiplexity & Cell Label Noise on Spike 101's 6 Real Datasets (`A2` / `A8`)
In frozen Spike 101 (`experiments/results/spike101.json`, `P225`), graded consensus over 20 sampled minimum circuits beats the kernel baseline on 4 of 6 real datasets (`wine`, `digits`, `credit_g`, `pima`), while `breast_cancer` (`d_graded_kernel = -0.0421`) and `diabetes` (`-0.0442`) remain kernel-like. Following `arXiv:2601.03220` (Finzi et al.), we test on the frozen Spike 101 binarized tasks (`spike101_raw/tasks.json`, `occam_*.json`) and locally loadable raw feature tables:

- **`H103A.1` (Cell noise vs circuit-kernel advantage):** Sample-weighted binary label entropy inside the 6-bit cells $H(Y \mid \text{cell})$ correlates negatively with `d_graded_kernel = agree_graded - agree_kernel` across all loadable raw datasets ($\rho < 0$).
- **`H103A.2` (Bounded-observer epiplexity vs circuit-kernel advantage):** Across all 6 frozen Spike 101 tasks, bounded-depth prequential / CV decision-tree epiplexity gain (excess over a 50-shuffle permutation baseline) correlates positively with `d_graded_kernel` ($\rho > 0$) and tracks circuit consensus margin $|2\hat{p}(x) - 1|$.

### Part 103B — Null-Calibrated Readout-Jacobian (`2611.33304`) & Spectral Ghost (`2601.20154`) via `cerp.gram_nulls`
Per P224 (Spike 100), raw hidden-state Gram cosine similarity suffers near-degeneracy against the centred state identity `Pc = P_perp` (`N5` in `cerp.gram_nulls`), reaching `~0.74`–`0.82` for centered random matrices (`N0`). Across `6` irreversible Spike 81 automata x `5` seeds (`hidden_dim = 64`, `fit >= 0.99`), we compare the standard state-centroid Gram $G_h$, the **readout-Jacobian Gram** $G_J$ ($J_o(s) = \mathbb{E}_{t: q_t = s}[\partial \text{logit}_t / \partial h_t]$), and the symmetrized **Spectral Ghost PMI operator** $K_{\text{PMI}}$ strictly against `cerp.gram_nulls` (`N0`–`N6`, `draws = 2000`):

- **`H103B.1` (Readout-Jacobian breaks `P_perp` degeneracy):** Median $\cos(G_J, P_\perp)$ is strictly lower than median $\cos(G_h, P_\perp)$ (by $\ge 0.05$), shifting alignment away from the isotropic state identity (`N5`).
- **`H103B.2` (Cross-seed Jacobian alignment survives nulls):** Across seed pairs `(i, j)` per automaton, cross-seed $\cos(G_J^{(i)}, G_J^{(j)})$ exceeds `N0`, `N1`, `N2`, and `N6` `p95` (`p_upper <= 0.01`).
- **`H103B.3` (Null-calibrated Spectral Ghost audit):** Evaluate $\cos(K_{\text{PMI}}, G(\lambda_0))$ and $\cos(K_{\text{PMI}}, W_c + W_o)$ explicitly against `N0`–`N6` (`draws = 2000`) and `candidate_agreement(..., P_perp)` to determine whether Spectral Ghost similarity exceeds chance (`N1`/`N6`) and separates from `P_perp` (`N5`).

---

## Results

Machine-readable artifact: [`experiments/results/spike103.json`](results/spike103.json).

### Part 103A — Epiplexity & Cell Noise on Spike 101 Real Datasets (`H103A.1` BROKEN, `H103A.2` BROKEN)

Raw feature matrices loaded locally for the 4 built-in `sklearn` datasets (`breast_cancer`, `wine`, `digits`, `diabetes`); OpenML fetches for `credit_g` and `pima` failed offline (`fetch_openml` returned empty body), so tree epiplexity and consensus margins were evaluated on all **6** frozen Spike 101 tasks (`spike101_raw/tasks.json`, `occam_*.json`) and raw per-cell label noise was evaluated on the **4** locally loadable datasets:

| Dataset | `d_graded_kernel` | Consensus margin | `epi_d2_excess` (bits) | `preq_d2` (bits) | Raw `H(Y\|cell)` | Raw Bayes err |
|---|---:|---:|---:|---:|---:|---:|
| `breast_cancer` | `-0.0421` | `0.9330` | `0.2186` | `-0.1638` | `0.3285` | `0.0776` |
| `wine` | `+0.0127` | `0.9494` | `0.5721` | `+0.0600` | `0.1148` | `0.0349` |
| `digits` | `+0.0292` | `0.9008` | `-0.2632` | `-0.5120` | `0.6376` | `0.2209` |
| `diabetes` | `-0.0444` | `0.9030` | `+0.3144` | `-0.2000` | `0.6609` | `0.2009` |
| `credit_g` | `+0.1237` | `0.9823` | `+0.4181` | `-0.0059` | — *(OpenML offline)* | — |
| `pima` | `+0.0357` | `0.9183` | `+0.2130` | `-0.1295` | — *(OpenML offline)* | — |

- **`H103A.1` (`BROKEN`, `n=4`):** `cell_noise_entropy_bits` vs `d_graded_kernel` gave Spearman $\rho = -0.400$ ($p = 0.600$), Pearson $r = -0.124$ ($p = 0.876$).
- **`H103A.2` (`BROKEN`, `n=6`):** Stratified CV tree epiplexity excess gave Spearman $\rho = -0.086$ ($p = 0.872$) at depth 2 and $\rho = -0.486$ ($p = 0.329$) at depth 3; prequential depth-2 epiplexity ($\rho = +0.371, p = 0.468$) and consensus margin ($\rho = +0.371, r = +0.664, p = 0.150$) trend positive but non-significant across 6 datasets. Notably, `breast_cancer` already has high consensus margin (`0.933`) and positive depth-2 tree epiplexity (`+0.2186` bits), yet remains kernel-dominated (`-0.0421`).

### Part 103B — Null-Calibrated Readout-Jacobian & Spectral Ghost (`H103B.1` HELD, `H103B.2` BROKEN, `H103B.3` HELD)

Evaluated across **6** irreversible Spike 81 automata (`pool` IDs `2, 4, 5, 7, 13, 19`, `min_fit = 1.000` across all 30 GRU-MLP runs x 5 seeds) calibrated against **`cerp.gram_nulls`** (`N0`–`N6`, `draws = 2000`):

| Metric / Comparison | Median across 6 automata | Null Calibration (`cerp.gram_nulls`) | Verdict |
|---|---:|---|---|
| State Gram vs identity: $\cos(G_h, P_\perp)$ | `0.7506` | Matches known P224 state-identity proximity | — |
| Readout-Jacobian vs identity: $\cos(G_J, P_\perp)$ | **`0.3686`** | Reduction of **`-0.3820`** vs $G_h$ | **`H103B.1` HELD** |
| Readout-Jacobian vs `WcWo` / `Wo` | `0.3238` / `0.3202` | vs `Wo`: `N1` $p_{\text{upper}} = 0.1149$, `N6` $0.1284$ | Below `Wo` noise floor |
| Cross-seed state Gram $\cos(G_h^{(i)}, G_h^{(j)})$ | `0.9636` | High consistency, inflated by $P_\perp$ alignment | — |
| Cross-seed Jacobian $\cos(G_J^{(i)}, G_J^{(j)})$ | `0.7018` | `N0` $0.0005$, `N2` $0.0092$, `N1` `0.0120`, `N6` `0.0145` | **`H103B.2` BROKEN** *(misses $\le 0.01$ on `N1`/`N6`)* |
| Spectral Ghost $\cos(K_{\text{PMI}}, G(\lambda_0))$ | **`0.6279`** | `N1` $p_{\text{upper}} = 0.0160 \le 0.05$, `N6` $0.0307 \le 0.05$; $\cos(K_{\text{PMI}}, P_\perp) = 0.6238 < 0.80$ | **`H103B.3` HELD** |
| Spectral Ghost $\cos(K_{\text{PMI}}, W_c + W_o)$ | `0.3497` | Shows $K_{\text{PMI}}$ tracks heat-smoothed $G(\lambda_0)$, not unsmoothed $W_c + W_o$ | — |

Per-automaton median readout-Jacobian alignment against `P_perp` dropped on every single automaton (`0.449`, `0.369`, `0.365`, `0.365`, `0.369`, `0.363` vs `0.630–0.849` for state Grams), confirming that Murphy & Brostow's Jacobian lens cleanly escapes the `P_perp` isotropy trap of P224, while focusing exclusively on output-boundary transitions reduces cross-seed reproducibility from `0.964` to `0.702`.

### Proof Dissimilarity Null Baseline (`cerp/proof_dissimilarity.py`)

Added cross-module random-pair null sampling (`n = 5000`, seed `20261202`), exact alpha-rename invariance check (`dissimilarity = 0.0`), and top-10 near-duplicate declaration audit: `1670` theorems across `93` files (`67898` within-module pairs), within-module `median_dissim = 0.9879` vs cross-module null median `0.9910` (`[p05=0.9556, p95=1.0000]`, `delta = -0.0031`, `5792` high-similarity pairs `>= 0.85`).
