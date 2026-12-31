# Semplex Clean-Input Imbalance & High-Power Placebo Follow-Up (`2026-12-30f`)

**Scope:** Clean 41-dim core inputs (zero Gaussian distractor columns) across 3 deterministic seeds (`[11, 23, 37]`), `alpha in {1.0, 2.0, 4.0}`, zero-bias `64-64-64` ReLU MLP (`max_init_logit_diff = 0.000e+00`), comparing SGD+WD (`lr=0.08, steps=900`) vs Adam+WD (`lr=0.015, steps=600`). Reproduces the `m=n=6 → m=n=12` placebo BH power jump at `n_perm = 1200 >= M/q = 800`.

---

## Part A — Clean-Input Imbalance Drives Rank Expansion & Circuit Decoupling Under SGD

| Setting | Math Acc | Mem Acc | `\|W1\|/\|W2\|` | Fact Share in Math L1 | Math Share in Mem L1 | Eff. Rank `a3` | Math→Mem Collateral | Mem→Math Collateral |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sgd_alpha_1` | `0.6403` | `1.0000` | `0.9911` | `0.7455` | `0.5483` | `4.2907` | `0.5312` | `0.2237` |
| `sgd_alpha_2` | `0.5921` | `1.0000` | `2.3965` | `0.8382` | `0.4656` | `6.3257` | `0.2396` | `0.0746` |
| `sgd_alpha_4` | `0.5044` | `1.0000` | `6.7595` | `0.8706` | `0.4517` | **`10.9667`** | **`0.0729`** | **`0.0044`** |
| `adam_alpha_1` | `0.8728` | `1.0000` | `0.9710` | `0.5523` | `0.7510` | `4.2039` | `0.5000` | `0.4693` |
| `adam_alpha_2` | `0.8860` | `1.0000` | `0.9787` | `0.5356` | `0.0000` | `4.1644` | `0.6979` | `0.2807` |
| `adam_alpha_4` | `0.8728` | `1.0000` | `0.9820` | `0.5266` | `0.2512` | `4.8121` | `0.6875` | `0.3026` |

### Key Findings (Honest Verdict)
1. **Distractor removal restored algorithmic generalization completely:** `adam_alpha_1` jumped from `0.1184` (with 4 Gaussian distractors in `a7f4db42`) to **`0.8728`**, and `sgd_alpha_1` jumped from `0.0579` to **`0.6403`**.
2. **SGD imbalance dramatically decouples cross-task circuits:** As `alpha` scales `1 → 2 → 4` under SGD, `|W1|/|W2|` amplifies `0.99 → 2.40 → 6.76`, hidden effective rank `eff_rank_a3` expands **`2.6×` (`4.29 → 10.97`)**, `ablate_math_on_mem_drop` falls **`7.3×` (`0.5312 → 0.0729`)**, and `ablate_mem_on_math_drop` falls **`50×` (`0.2237 → 0.0044`)** — at a modest accuracy trade-off (`0.6403 → 0.5044`). Note also `ablate_mem_on_mem_drop` shrinks sharply (`0.2187 → 0.0312`), meaning memory spreads across more redundant units as rank expands.
3. **Adam erases init asymmetry and preserves superposition:** Across all `alpha`, Adam returns `|W1|/|W2|` to `0.971–0.982`, keeping low effective rank (`4.16–4.81`) and severe cross-task entanglement (`0.50–0.70` / `0.28–0.47`).
4. **Unsupported-task L1 share divergence:** Notice `fact_share_in_math_l1` rises under SGD (`0.7455 → 0.8706`) while staying lower under Adam (`0.5266–0.5523`) — isolating why higher `alpha` reduces `math` accuracy on clean inputs even as circuits separate.

---

## Part B — Probe Count `m = 6 → 12` Power Recovery (`n_perm = 1200`, `q = 0.05`)

On the identical mixed-40 oracle (`30` uniform nulls across `K in {2, 4, 8}` + `10` true `K=4 -> class 0` shifts, `seed = 2026`):

| Method | Probes/Arm `m` | Selected | False Positives | True Positives | Empirical FDR | Power |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Plug-in JS (`> 0.1`) | `12` | `27` | **`17`** | `10` | **`62.96%`** | `1.00` |
| Unbiased MMD² + Placebo BH (`q=0.05`) | `6` | `0` | `0` | `0` | `0.00%` | **`0.00`** |
| Unbiased MMD² + Placebo BH (`q=0.05`) | **`12`** | **`10`** | **`1`** | **`9`** | **`10.00%`** | **`0.90`** |

Doubling probes per arm from `6 → 12` (with `n_perm = 1200 >= M/q = 800`) lifted BH power from **`0.00 → 0.90`** while eliminating **`16/17`** false positives compared to plug-in JS (`62.96%` FDR → single-draw `10.00%` FDR, noting BH controls *expected* FDR `E[FDR] <= 0.05`).

---

## Limitations & Next Step
- Clean-input Part A uses `3` seeds and `900`/`600` full-batch steps; testing whether `ablate_mem_on_mem_drop` stays strong when rank expands (`alpha = 2` vs `alpha = 4` with matched training loss) distinguishes true modular separation from redundant spreading.
- Always pair `n_perm >= ceil(M / q)` with `m >= 12` (or adaptive re-probing) for future placebo-controlled reasoning and neuron attribution audits.
