"""WP-6a: Jacobian-Space PRH, Plato's Imprint Weight Conjugation, and Partially Canonical Axes.

Tests three exact structural predictions synthesized from the 2026-12-02 literature batch:
  1. Jacobian-space O(d) x R_+ gauge transport (arXiv:2611.33304) preserves pairwise
     Jacobian cosines and normalized Gram matrices across distinct gauge realizations,
     while general non-orthogonal linear shears distort them.
  2. Single-layer Procrustes activation swap vs Plato's Imprint (divergentlabs.xyz/blog/platos-imprint):
     grafting rotated hidden activations h_1 into un-conjugated downstream weights breaks the
     downstream map, whereas exact zero-gradient weight conjugation (W_1' = R^T W_1, W_mid' = W_mid R)
     recovers the target output map up to machine precision (~1e-15).
  3. Partially canonical axes (arXiv:2611.26920) & Lexotomy interface symmetry: elementwise
     nonlinearities (ReLU) break O(d) symmetry down to coordinatewise permutations S_d
     (non-zero equivariance defect under dense R in O(d), exact 0.0 defect under P in S_d).

Run:
  python -m experiments.audits.jacobian_and_imprint_gauge_audit
"""

from __future__ import annotations

import json
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "experiments" / "results" / "jacobian_and_imprint_gauge_audit.json"


def _relu(x: np.ndarray) -> np.ndarray:
    return np.maximum(x, 0.0)


def _mlp_forward_and_jacobian(
    X: np.ndarray,
    W1: np.ndarray,
    W2: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """2-layer tanh MLP f(X) = tanh(X @ W1.T) @ W2.T and exact per-sample Jacobians (n, d_out, d_in)."""
    Z1 = X @ W1.T
    H1 = np.tanh(Z1)
    Y = H1 @ W2.T
    d_act = 1.0 - H1 * H1  # (n, d_hid)
    # J[i] = W2 @ diag(d_act[i]) @ W1 -> shape (n, d_out, d_in)
    J = np.einsum("oh,nh,hi->noi", W2, d_act, W1)
    return Y, J


def _fit_procrustes_scale(A: np.ndarray, B: np.ndarray) -> tuple[np.ndarray, float]:
    """Closed-form orthogonal Procrustes + scalar scale: min ||s (A @ R) - B||_F, R in O(d)."""
    U, _, Vt = np.linalg.svd(A.T @ B, full_matrices=False)
    R = U @ Vt
    denom = max(float(np.sum(A * A)), 1e-12)
    s = float(np.sum((A @ R) * B) / denom)
    return R, s


def run_jacobian_imprint_audit(
    seed: int = 20261202,
    n_samples: int = 24,
    d_in: int = 8,
    d_hid: int = 12,
    d_out: int = 6,
    save_json: bool = True,
) -> dict:
    """Execute the 3-part Jacobian PRH, Plato's Imprint, and canonical-axes audit."""
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n_samples, d_in))

    # Part 1: Jacobian-space O(d_out) x R_+ invariance vs non-orthogonal shear
    W1 = rng.normal(scale=0.6, size=(d_hid, d_in))
    W2_A = rng.normal(scale=0.5, size=(d_out, d_hid))
    R_out, _ = np.linalg.qr(rng.normal(size=(d_out, d_out)))
    s_out = 1.4
    W2_B = s_out * (R_out.T @ W2_A)

    # Non-orthogonal shear distortion control
    M_shear = np.eye(d_out) + 0.45 * rng.normal(size=(d_out, d_out))
    W2_shear = M_shear @ W2_A

    _, J_A = _mlp_forward_and_jacobian(X, W1, W2_A)
    _, J_B = _mlp_forward_and_jacobian(X, W1, W2_B)
    _, J_S = _mlp_forward_and_jacobian(X, W1, W2_shear)

    def _gram_norm(J: np.ndarray) -> np.ndarray:
        flat = J.reshape(J.shape[0], -1)
        G = flat @ flat.T
        return G / max(float(np.linalg.norm(G)), 1e-12)

    G_JA = _gram_norm(J_A)
    G_JB = _gram_norm(J_B)
    G_JS = _gram_norm(J_S)
    jac_gauge_gram_diff = float(np.linalg.norm(G_JA - G_JB))
    jac_shear_gram_diff = float(np.linalg.norm(G_JA - G_JS))

    # Recover orthogonal gauge directly from stacked transposed Jacobian columns
    R_jac_hat, s_jac_hat = _fit_procrustes_scale(
        J_A.transpose(0, 2, 1).reshape(-1, d_out),
        J_B.transpose(0, 2, 1).reshape(-1, d_out),
    )
    J_B_rec = s_jac_hat * np.einsum("noi,oj->nji", J_A, R_jac_hat)
    jac_procrustes_rec_err = float(np.linalg.norm(J_B_rec - J_B) / max(float(np.linalg.norm(J_B)), 1e-12))

    # Part 2: Plato's Imprint — single-layer activation swap collapse vs zero-grad weight conjugation
    W_mid_A = rng.normal(scale=0.6, size=(d_hid, d_hid))
    R_hid, _ = np.linalg.qr(rng.normal(size=(d_hid, d_hid)))
    # Partner brain B represents same concept in rotated internal coordinates (h_B = h_A @ R_hid)
    # Wait: if W1_B = R_hid.T @ W1 (rows rotated), then X @ W1_B.T = (X @ W1.T) @ R_hid = h_A @ R_hid.
    W1_B = R_hid.T @ W1
    h_A = X @ W1.T
    h_B = X @ W1_B.T
    y_A = np.tanh(h_A @ W_mid_A.T) @ W2_A.T

    # Naive single-layer activation swap (inserting h_B into un-rotated A without W_mid alignment)
    y_unaligned_swap = np.tanh(h_B @ W_mid_A.T) @ W2_A.T
    naive_swap_rel_err = float(np.linalg.norm(y_unaligned_swap - y_A) / max(float(np.linalg.norm(y_A)), 1e-12))

    # Fit Procrustes R_hat mapping B's internal basis back to A (B @ R_hat ~ A)
    R_hat_BtoA, s_hat_BtoA = _fit_procrustes_scale(h_B, h_A)
    # Activation-aligned single-layer swap recovers A cleanly ONLY when R_hat restores basis:
    y_act_aligned = np.tanh((s_hat_BtoA * (h_B @ R_hat_BtoA)) @ W_mid_A.T) @ W2_A.T
    act_aligned_rel_err = float(np.linalg.norm(y_act_aligned - y_A) / max(float(np.linalg.norm(y_A)), 1e-12))

    # Permanent zero-gradient weight conjugation ("imprint" into B's weights: W_mid_B_imp = W_mid_A @ R_hat_BtoA.T * s_hat_BtoA)
    # Since h_B @ (W_mid_A @ R_hat_BtoA.T).T = h_B @ R_hat_BtoA @ W_mid_A.T == (h_B @ R_hat_BtoA) @ W_mid_A.T!
    W_mid_B_imprint = s_hat_BtoA * (W_mid_A @ R_hat_BtoA.T)
    y_B_imprint = np.tanh(h_B @ W_mid_B_imprint.T) @ W2_A.T
    weight_imprint_rel_err = float(np.linalg.norm(y_B_imprint - y_A) / max(float(np.linalg.norm(y_A)), 1e-12))

    # Part 3: Partially canonical axes — ReLU breaks O(d_hid) rotational gauge down to S_d permutations
    lhs_rot = _relu(h_A @ R_hid)
    rhs_rot = _relu(h_A) @ R_hid
    relu_dense_orth_defect = float(np.linalg.norm(lhs_rot - rhs_rot) / max(float(np.linalg.norm(lhs_rot)), 1e-12))

    perm = rng.permutation(d_hid)
    P_perm = np.eye(d_hid)[perm]
    lhs_perm = _relu(h_A @ P_perm)
    rhs_perm = _relu(h_A) @ P_perm
    relu_perm_defect = float(np.linalg.norm(lhs_perm - rhs_perm) / max(float(np.linalg.norm(lhs_perm)), 1e-12))

    out = {
        "seed": seed,
        "dims": {"n_samples": n_samples, "d_in": d_in, "d_hid": d_hid, "d_out": d_out},
        "part1_jacobian_prh_gauge": {
            "jacobian_gram_diff_under_O_d_R_plus": jac_gauge_gram_diff,
            "jacobian_gram_diff_under_shear": jac_shear_gram_diff,
            "jacobian_procrustes_rec_err": jac_procrustes_rec_err,
        },
        "part2_platos_imprint_conjugation": {
            "naive_single_layer_swap_rel_err": naive_swap_rel_err,
            "activation_aligned_swap_rel_err": act_aligned_rel_err,
            "weight_conjugated_imprint_rel_err": weight_imprint_rel_err,
            "zero_grad_imprint_exact": bool(weight_imprint_rel_err < 1e-12),
        },
        "part3_partially_canonical_axes": {
            "relu_equivariance_defect_dense_O_d": relu_dense_orth_defect,
            "relu_equivariance_defect_permutation_S_d": relu_perm_defect,
            "nonlinearity_breaks_O_d_to_S_d": bool(relu_dense_orth_defect > 0.10 and relu_perm_defect < 1e-12),
        },
    }
    if save_json:
        OUT_JSON.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    print(json.dumps(run_jacobian_imprint_audit(), indent=2))
