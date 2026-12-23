# Clean-Room CPU Audit Spikes — 2026-12-23 Batch (6 `TRIAL` Papers)

All three scripts are pure NumPy on CPU (`< 100 MB` RAM, 5 seeds `0..4`, zero code copied from external repositories).

## 1. Res-JEPA (`arXiv:2612.30832`) + Where Structure Enters a World Model (`arXiv:2611.27149`)
- **Script:** `spike_res_jepa_structure_rollout.py` (`266.27s`)
- **Data:** `results_res_jepa_structure_rollout.json`

| Model | 20-step state err | 20-step rel. energy drift | PRAG action `R²` | Residual bg energy share |
|---|---:|---:|---:|---:|
| `M1_full` (entangled full-state linear) | `0.8048` | `0.5474` | `0.9643` | `0.0028` |
| `M2_aux_energy` (+ passive energy readout) | `0.8048` | `0.5474` | `0.9643` | `0.0028` |
| `M3_res_jepa` (bilinear residual + ORAG/PRAG) | **`0.0049`** | **`0.0019`** | `0.8998` | `0.0001` |
| `M4_cayley_res_jepa` (unsupervised SVD + Cayley skew-sym) | `0.0086` | `0.0082` | `0.8958` | **`0.0000`** |

- **Takeaway:** Confirms both papers on CPU: (a) passive auxiliary conserved-quantity readout (`M2`) leaves 20-step rollout error and energy drift identical to `M1` (`0.8048` / `0.5474`); (b) residual dynamics (`M3`) cuts 20-step state error **164×** and energy drift **288×**; (c) embedding an exact Cayley orthogonal update on the unsupervised SVD action subspace (`M4`) drives residual distractor leakage to **`0.0000`** (exact orthogonal-complement preservation), with tiny residual error from finite-sample SVD subspace estimation vs `M3`'s bilinear fit.

## 2. JEPA Hard-Whitening Vacuity (`arXiv:2611.16182`) + Riemannian Pullback MSA (`arXiv:2603.28764`)
- **Script:** `spike_msa_and_jepa_gauge_vacuity.py` (`2.024s`)
- **Data:** `results_msa_and_jepa_gauge_vacuity.json`
- **Part A (`#46` same-state hard-whitened JEPA, `d_z = 8, k = 2`):**
  - Covariance error: `4.13e-15` (both `Z1`, `Z2`), same-state loss: `0.0`.
  - Unanchored task-subspace residual: **`4.000`** (exact `2k = 4.0`, confirming vacuous rotational uniqueness!).
  - Dynamics-aligned / paired Procrustes MSE: **`4.69e-31`** / **`1.48e-29`** (collapses once anchors couple states).
- **Part B (`#06` Pullback MSA vs Linear CKA):**
  - Isometric rotation: `MSA = 1.000`, `CKA = 1.000`.
  - Nuisance test: `MSA` (clean vs extra small `0.1x` linear coordinate) = **`0.99995`**, while `CKA` (clean vs `10x` static orthogonal nuisance) collapsed to **`0.0506`** (caveat: functional vs static nuisance tested distinct extrinsic perturbations; both illustrate intrinsic Jacobian invariance vs extrinsic variance sensitivity).
  - Rich radial ReLU features vs true radial target geometry: **`MSA = 0.8958`** vs **`CKA = 0.2356`**.

## 3. MergeWorld Retention & Allocation (`arXiv:2612.30467`) + Shannon's Ruler / Structance (`arXiv:2612.32776`)
- **Script:** `spike_merge_retention_and_structance.py` (`36.067s`)
- **Data:** `results_merge_retention_and_structance.json`
- **Part A (`#09` MergeWorld toy MLP, matched steps):**
  - `100/0` disjoint merge: shared acc **`1.000`**, exclusive pre-merge **`1.000`** → merged **`0.4708`** (**`52.9%` silent exclusive-fact drop**!).
  - Per-fact `ΔNLL` screening: **`AUROC = 1.000`** (exclusive vs shared), **`AUROC = 0.9947`** (dropped facts).
  - `75/25` dual-branch allocation: shared acc **`1.000`**, exclusive merged **`0.5917`** (**`+12.08 pp` gain** at matched step budget).
- **Part B (`#36` Structance across `N ∈ {32..1024}` at matched `H(Y) = log 2`):**
  - `pure_noise`: `structance = 0.0000` (`IG_final = 0.0000`).
  - `half_noisy_nerode` (4-state parity, 25% flips): `structance = 0.0610` (`IG_final = 0.1216`).
  - `det_nerode` (deterministic 4-state parity): `structance = 0.7120` (`IG_final = 0.6607`).
