# Semplex Breakthrough Attack 3 — Layer Imbalance, Distractor Share & Placebo-Controlled Attribution (`2026-12-30e`)

**Scope:** CPU-only NumPy audit (`cerp/audits/spike_imbalance_placebo_collateral_dec30e.py`), 5 deterministic seeds (`[11, 23, 37, 41, 53]`), zero-bias `64-64-64` ReLU MLP trained jointly on 4-bit binary addition (`math`, 180 train / 76 test), 32 arbitrary facts (`mem`), and **4 explicit zero-label Gaussian distractor input columns** (directly measuring `P550` unsupported-feature relative weight share).

**Verification & Integrity:** `max_init_logit_diff = 0.000e+00` across `alpha in {1.0, 2.0, 4.0}` (exact bitwise function-preserving scaling invariance at init).

---

## Part A — Distractor Absorption & SGD vs Adam Imbalance Asymmetry

| Setting | Math Acc | Mem Acc | `\|W1\|/\|W2\|` | Unsupported Share (`init = 0.2952`) | Eff. Rank `a3` | Math→Mem Collateral | Mem→Math Collateral |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sgd_alpha_1` | `0.0579` | `1.0000` | `0.9919` | `0.4625` | `9.8836` | `0.2062` | `0.0105` |
| `sgd_alpha_2` | `0.0553` | `1.0000` | `2.3919` | `0.3498` | `11.2212` | `0.1312` | `-0.0211` |
| `sgd_alpha_4` | `0.0316` | `1.0000` | `6.9780` | `0.3024` | `14.3160` | `0.0688` | `-0.0237` |
| `adam_alpha_1` | `0.1184` | `1.0000` | `0.9868` | `0.5520` | `8.3957` | `0.1750` | `0.0237` |
| `adam_alpha_2` | `0.0868` | `0.9938` | `1.0494` | `0.4876` | `8.9255` | `0.1250` | `0.0053` |
| `adam_alpha_4` | `0.0868` | `1.0000` | `1.0063` | `0.6048` | `9.2770` | `0.1375` | `0.0053` |

### Key Empirical Findings (Honest Verdict)
1. **Distractor-noise capture crushed algorithmic generalization:** Compared against the clean `7cdba6c` trunk (`math = 0.8579`), adding just **4 Gaussian distractor columns** collapsed `math` accuracy to `0.1184` (Adam) and `0.0316–0.0579` (SGD) while `mem` stayed `~1.0`. The 4 noise columns absorbed **`46.3%–60.5%`** of `W1` norm (up from `29.5%` at init), proving that under finite joint training with arbitrary memorization targets, unsupported features actively hijack first-layer capacity instead of passively decaying.
2. **Sharp SGD vs Adam imbalance asymmetry:** **Adam** erased initial layer-scale imbalance (`|W1|/|W2| = 0.9868–1.0494` across all `alpha`), whereas **SGD** amplified it (`0.9919 → 2.3919 → 6.9780`).
3. **Effective rank & collateral trade-off:** Higher `alpha` increased hidden participation ratio `eff_rank_a3` under both optimizers (`SGD: 9.88 → 14.32`, `Adam: 8.40 → 9.28`) while reducing `ablate_math_on_mem_drop` under SGD (`0.2062 → 0.0688`).

---

## Part B — Unbiased $\widehat{\text{MMD}}^2$ + Permutation Placebo + BH FDR vs Plug-in JS Divergence

Motivated by *Did That Step Matter? Placebo-Controlled Discovery of Pivotal Steps in LM Reasoning* (Muse `#31456551–31456556`).

### 1. Entropy-Scaling Null Bias (`m = n = 6` probes/arm, 40 trials/K at `n_perm = 1200`)

| Null Regime | Mean Plug-in JS | Plug-in JS FP Rate (`> 0.1`) | Mean Unbiased MMD² |
| :--- | ---: | ---: | ---: |
| `K = 2` | `0.0537` | `0.100` | `-0.0500` |
| `K = 4` | `0.2022` | **`0.825`** | `-0.0575` |
| `K = 8` | **`0.4943`** | **`1.000`** | **`+0.0139`** |

On the **mixed 40-step oracle** (`30` null + `10` true shifted `K=4 -> class 0`, `m=n=6`):
- **Plug-in JS (`> 0.1`):** `30` selected, **`20` false positives**, `10` true positives (**`empirical_fdr = 66.67%`**).
- **Permutation Placebo + BH (`q = 0.05`, `n_perm = 1200`):** `1` selected, **`0` false positives**, **`empirical_fdr = 0.00%`**, **`power = 0.10`**.

### 2. Two Concrete Audit Rules Discovered
1. **Discrete permutation floor trap (caught in initial `n_perm = 200` run):** For BH across `M` tests at level `q`, `n_perm = 200` gives `p_min = 1/201 = 0.00498 > q/M = 0.05/40 = 0.00125`, making discovery mathematically impossible (`power = 0.0`). Always enforce **`n_perm >= ceil(M / q)`**.
2. **Small-probe power ceiling:** With `m = n = 6` probes per arm, `C(12,6) = 924` bounds exact two-sample resolution; BH controls FDR rigorously (`0.0%`) but misses moderate shifts (`power = 0.10` at `n_perm = 1200`, and `0/48` neurons selected at `16` split draws on the distractor-degraded MLP vs naive top-12 `math_drop = 0.1579`, `mem_drop = 0.1875`). Use `m = n >= 12` or adaptive re-probing on zero-discovery traces.

---

## Limitations & Next Step
- This run isolates the *joint memorization + distractor noise* regime where `math` collapses under both optimizers; next, re-run with clean core inputs (`d_core = 41`, no Gaussian distractors) OR stronger weight decay on `W1` to separate pure `P550` relative decay from distractor capture.
- All outputs are reproducible from `cerp/audits/results_imbalance_placebo_collateral_dec30e.json`.
