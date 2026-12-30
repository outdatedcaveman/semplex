# Semplex CPU Audit Report — 2026-12-30 Batch

Strictly CPU-only pure-NumPy 5-seed spikes (no GPU touched; peer `#601` owns GTX 1650).
Reproduce: `python -m cerp.audits.spike_signrank_grassmann_dec30` (runtime **10.934 s**)
and `python -m pytest tests/test_signrank_grassmann_dec30.py tests/test_pb_dp_lrat.py tests/test_synesism_bridge.py -q` (**13 passed**).
Raw metrics: [`results_signrank_grassmann_dec30.json`](results_signrank_grassmann_dec30.json).

## Part A — Sign-Rank, Monochromatic Rectangles & 25-bit `𝔽₂` Projection (`arXiv:2612.44110`)

Source: Fang, Hatami, Hatami & Hosseini (2026), *Constant-Cost Randomized Communication: Monochromatic Rectangles and Sign-Rank*.

- **Forster spectral lower bound on Sylvester–Hadamard matrices:** `rk_±(H_4) ≥ 2.000`, `rk_±(H_16) ≥ 4.000`, `rk_±(H_64) ≥ 8.000` (exact `√N` match to machine precision).
- **Sherstov–Storozhenko 25-bit bilateral `𝔽₂` projection test (`m = ℓ = 8`, 5 seeds × 80 pairs):**
  - `rank_𝔽₂(X + Y) ≤ 1` acceptance rate: **1.000** (exact completeness).
  - `rank_𝔽₂(X + Y) ≥ 2` acceptance rate: **0.000** (well below the theoretical `3/16 = 0.1875` bound).
- **Exact `512 × 512` `𝔽₂^{3×3}` unshifted vs subspace-shifted (`dim H = 3`, 5 seeds) coset audit:**
  - Unshifted `F(X,Y) = 1[rank(X⊕Y) ≤ 1]` exhibits the paper's exact upper-left `2×2` (`0` vs `I₂`) monochromatic `0`-rectangle of density **`1/256 = 0.00390625`** (`all_zero = True`).
  - Random 3-dimensional subspace shift `H` breaks that planted rectangle (`all_zero = False` on every seed), cuts greedy-probed max `0`-rectangle density **3.75×** (`0.00549 → 0.00146`), and lifts the Forster sign-rank lower bound **2.43×** (`1.2427 → 3.0255`).

## Part B — Planeswalkers Grassmannian Gain-Core Adapters (`arXiv:2612.17813v1`)

Source: Olszowiec et al. (2026), *Planeswalkers: Grassmannian Learning for Parameter-Efficient Fine-Tuning*.

- **Frozen-Factor Core (FFC) energy retention law (`n = m = 64, r = 4`, 5 seeds × 100 trials):** empirical mean **`0.003883`** vs theoretical `r² / (n m) =` **`0.00390625`** (0.59% relative gap).
- **Out-of-window planted rank-`r` target (`n = m = 64, r = 4`, 160 steps, 5 seeds; fair non-exploding Euclidean lr `0.004`):**

| Adapter | Params | Mean Rel. Fro. Error | Mean Gram `κ` |
| --- | ---: | ---: | ---: |
| FFC (`B M A`, frozen) | 16 | 0.79441 | — |
| GGCA (`diag(d) B M A`, gain-orbit) | 80 | **0.03098** | **1.000000** (QR basis) |
| Grassmannian QR (`Gr(r, n)`) | 272 | 0.48362 | **1.000000** |
| Euclidean LoRA-FA (un-retracted) | 272 | 0.11884 | 2.8764 |

*(Note: matching the Grassmannian step size `0.12` on un-retracted Euclidean factors overflowed to NaN/SVD non-convergence, confirming the stabilizing effect of QR retraction; lowering `lr_e` to `0.004` yields a fair converging comparison where Euclidean still drifts to `κ = 2.876` while QR retraction stays at `κ = 1.000000` to `< 1e-12`.)*
