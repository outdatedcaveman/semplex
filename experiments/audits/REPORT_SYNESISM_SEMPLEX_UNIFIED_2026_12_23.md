# Semplex ↔ Synesism Unified Bridge Report (2026-12-23)

- **Branch:** `gemini/jepa-persistent-attractor-spike` (`semplex-dec18-wt`)
- **Change card:** `2026-12-23-semplex-synesism-bridge-unified`
- **Tests:** `pytest -q tests/test_synesism_bridge.py tests/test_distinction.py` → **`19 passed in 0.46s`**
- **Unified CPU spike:** `python experiments/audits/spike_synesism_semplex_unified_bridge.py` → **`PASS` (`0.3842s`, 5 seeds `[101..505]`, pure NumPy, zero external downloads)**

## 1. Operational Bridge (`cerp/synesism_bridge.py`)

Directly imports `cerp.distinction` (`ResourceOccurrence`, `ResourceMode`, `resource_context_well_formed`, `resource_supports`, `dyadic_molarity_equivalent`, `binary_partition_profile`) and implements the exact contract from `SYNESISM_C20_RESOURCE_CALCULUS_BRIDGE.md` §8 and `SYNESISM_MODULE_SEMANTICS_DESIGN.md` §8, mirrored in Synesism's Cubical Agda module `P0SemplexBridge.agda` (`M432`):

1. **`ResourceProfile` & `SynesismUsageAdapter`:** Enforces injective `token_to_var` mapping and verifies exact adequacy between Semplex `linearCount(Γ, A)` and Synesism C-20 / `M428` usage vectors (`verify_count_correspondence`).
2. **`certify_beta_dap` (`DAPBetaCertificate`):** Emits conservation/failure certificates for linear (`G = 1`, conserved), weakening (`G = 0`, erasure), contraction (`G ≥ 2`, duplication), and `M428` uncoupled-`λ` presupposition failures.
3. **`SynesismSystemState`, `ModuleSlice`, `check_allocated_unitarity`, `check_overlap_unitarity`, `glue_module_cover`:** Keeps allocated-share (`Σ w_i = total`) strictly separate from overlap-measure (`w_a + w_b - overlap = total`), matching the Agda witness (`w₁=2, w₂=2, c=1, total=3`), and enforces synod-anchor equality, validity predicates, and overlap value agreement before gluing.

## 2. Unified Dec-23 Benchmark Results (5-seed means, `0.3842s`)

### Part A — Gauge-Invariant World-Model Diagnostics (`#21, #35, #46, #06, #12, #36, #51`)

| Metric | Baseline / Bad | Method / Good | Note |
|---|---|---|---|
| Cayley background leak (`#35`) | passive OLS nonzero | **`0.0000`** | Skew-symmetric Cayley dynamic block isolates rotation |
| Group-invariance error (`#12` Nielsen–Okamura) | Euclidean: `1.7615` | Fisher–Rao: **`1.33e-16`** | Exact invariance under joint location-scale action |
| Rich minus lazy similarity (`#06`, `#46`) | — | MSA **`+0.4141`**, CKA **`+0.4315`** | Pullback `G = JᵀJ` invariant to orthogonal `Q` |
| Markov lumpability residual (`#51` Rosas) | bad partition: `0.4000` | good partition: **`0.0000`** | Exact computational closure test |
| Structance (`#36`) | IID noise: `0.00106` | periodic: **`1.00000`** | Clean information-gain separation |

### Part B — Unified Zero-SGD Surgery & Merge Pipeline (`#09, #01, #44, #14`)

| Metric | Naive / Baseline | Unified Method | Gain |
|---|---|---|---|
| Exclusive-fact merge retention (`#09`) | `0.495` (`100/0`) | **`0.880`** (`75/25` dual-branch) | **`+38.5 pp`** |
| Top-3 deletion softmax KL (`#01` V-KL) | `0.01553` (magnitude) | **`0.000286`** (centered `act_var · Var_c(W)`) | **`54.3×` lower KL** |
| 4-bit edit retention (`#44`) | `0.495` (nearest round) | **`0.997`** (`1-ULP Signal-Lock`) | **`+50.2 pp`** |
| Perturbation noise MSE (`#14`) | `1.8783` (unpaired) | **`9.48e-07`** (paired) | **`1.98M×` tighter** |

**Key empirical note from Part B:** On the first run, uncentered `act_var * ||W_j||²` actually *underperformed* magnitude (`0.000241` vs `0.000123`) when `W[0,:]` carried a softmax-invariant constant shift across classes. Switching to class-centered `act_var * Var_c(W_j)` fixed the metric to measure true logit-contrast sensitivity and cut KL **`54.3×`**.

## 3. Honest Scope Boundary
- Python bridge validates finite occurrence contexts, DAP certificates, and two-slice gluing; full exponential modality (`!A`), cut admissibility across the interface, and general `n`-slice sheaf descent remain open (`SYNESISM_C20_RESOURCE_CALCULUS_BRIDGE.md` §9).
- All spike runs are controlled pure-NumPy CPU benchmarks (zero 1B+ LLM downloads on the 8 GB host).
