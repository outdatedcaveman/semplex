# Semplex Audit Report: Kubo–Ando `W_c^{-1} # W_o`, Reverse-Lumpability & Blackwell Order (2026-12-24)

**Script:** `experiments/audits/spike_kubo_ando_reverse_lumpability.py` (`181.65 ms`, pure NumPy, deterministic)
**Module:** `cerp/kubo_ando.py`
**Tests:** `tests/test_kubo_ando.py` + `tests/test_synesism_bridge.py` + `tests/test_distinction.py` → **`23 passed in 1.86s`**

## 1. Tensor Congruence Equivariance (`W_c^{-1} # W_o` vs `W_c + W_o`)

Under an invertible state-basis change $x' = S x$, controllability transforms contravariantly ($W_c' = S W_c S^\top$, so $(W_c')^{-1} = S^{-\top} W_c^{-1} S^{-1}$) while observability transforms covariantly ($W_o' = S^{-\top} W_o S^{-1}$).

Across 5 random well-conditioned non-orthogonal transforms `S` (`min ||S^T S - I||_F = 3.4914`):

| Quantity | Max/Min Relative Error | Verdict |
|---|---|---|
| Kubo–Ando `(0,2)`-tensor midpoint `W_c^{-1} # W_o` | max **`4.47e-15`** | Exact congruence equivariance |
| Hankel spectrum `eig(W_c W_o)` | max **`2.14e-15`** | Exact similarity invariance |
| Legacy `W_c + W_o` (tested as covariant) | min **`0.2750`** | Fails coordinate invariance |
| Legacy `W_c + W_o` (tested as contravariant) | min **`0.2538`** | Fails coordinate invariance |

## 2. Reverse-Lumpability Obstruction (`open_question_about #235`, `horizon = 8`)

3-state Markov chain with 2-block quotient $Q = \{\{0,1\}, \{2\}\}$ and quotient-aligned `B, C` (columns in `im(P_Q)`):

| Chain | `||(I-P_Q) T P_Q||_F` | `||(I-P_Q) T^T P_Q||_F` | `||[P_Q, W_c]||_F` | `||[P_Q, W_o]||_F` | `||[P_Q, W_c + W_o]||_F` |
|---|---|---|---|---|---|
| `forward_lumpable_only` | `2.78e-17` | **`0.6000`** | `1.40e-15` | **`3.7055`** | **`3.7055`** |
| `forward_and_adjoint_invariant` | `0.0` | `0.0` | `0.0` | `1.57e-16` | `1.26e-15` |

Forward lumpability alone preserves `W_c` on quotient-aligned inputs but fails to prevent `W_o` (and therefore `W_c + W_o`) from leaking out of the semantic quotient subspace; adjoint-invariance closes the leak to machine precision.

## 3. Blackwell Incomparability Witness (`contradicts #279`)

Channels: `BSC(p = 0.2)` (`C = 0.2781 bits`) vs `BEC(e = 0.6)` (`C = 0.4000 bits`), uniform prior `(0.5, 0.5)`.

- `BSC(0.2) -> BEC(0.6)` garbling: **infeasible** (`zero-entry contradiction on outcome 2: (1-p)M02+pM12=0 forces M02=M12=0, incompatible with pM02+(1-p)M12=0.4000`).
- `BEC(0.6) -> BSC(0.2)` garbling: **infeasible** (`requires |a - c| = 1.5000 > 1 for M' entries in [0, 1]`).
- Task 1 (symmetric 0–1 classification): `BSC(0.2)` risk **`0.20`** < `BEC(0.6)` risk **`0.30`** (`BSC` strictly better).
- Task 2 (abstention with loss `0.15`): `BEC(0.6)` risk **`0.09`** < `BSC(0.2)` risk **`0.15`** (`BEC` strictly better).

Confirms constructively that no scalar currency (including Shannon capacity) can faithfully represent the universal task-independent Blackwell order.
