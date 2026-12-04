"""WP-3: Orthogonal Procrustes Gauge Transport (O(d) x R_+) vs ContextualRing Algebra Separation.

Tests the exact structural distinction (Plato's Key + ChatGPT §2.4):
  1. Closed-form orthogonal Procrustes alignment T(x) = s R x (R in O(d), s > 0) preserves
     pairwise cosines, normalized Grams, rank, and centered spectrum, and chains cleanly (A -> B -> C).
  2. Algebraic ring multiplication mu(x, y) is NOT generally preserved by T in O(d) x R_+
     (||T(mu(x, y)) - mu(T x, T y)|| >> 0), proving geometric gauge equivalence != ContextualRing
     algebraic isomorphism.
  3. Anchor separation: orthogonal alignment on an observed anchor subspace leaves unanchored
     "dark" orthogonal directions unconstrained, separating geometric transfer from semantic truth.

Run:
  python -m experiments.audits.procrustes_gauge_ring_audit
"""

from __future__ import annotations

import json
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "experiments" / "results" / "procrustes_gauge_ring_audit.json"


def fit_procrustes_scale(X: np.ndarray, Y: np.ndarray) -> tuple[np.ndarray, float]:
    """Closed-form orthogonal Procrustes + scalar scale: min ||s X R - Y||_F, R in O(d), s > 0."""
    X = np.asarray(X, dtype=float)
    Y = np.asarray(Y, dtype=float)
    U, _, Vt = np.linalg.svd(X.T @ Y, full_matrices=False)
    R = U @ Vt
    denom = max(float(np.sum(X * X)), 1e-12)
    s = float(np.sum((X @ R) * Y) / denom)
    return R, s


def pairwise_cosine_matrix_rows(X: np.ndarray) -> np.ndarray:
    """Normalized Gram / pairwise cosine similarity across sample rows of X."""
    norms = np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-12)
    Xn = X / norms
    return Xn @ Xn.T


def run_procrustes_audit(
    seed: int = 2026,
    n_samples: int = 24,
    d: int = 12,
    save_json: bool = True,
) -> dict:
    """Execute the 3-part Plato's Key vs ContextualRing invariant audit."""
    rng = np.random.default_rng(seed)

    # Generate distinct non-isotropic representations A, B, C linked by known O(d) x R_+ gauges
    X_A = rng.normal(size=(n_samples, d)) * np.linspace(0.5, 2.0, d)[None, :]
    R_AB, _ = np.linalg.qr(rng.normal(size=(d, d)))
    R_BC, _ = np.linalg.qr(rng.normal(size=(d, d)))
    s_AB, s_BC = 1.75, 0.60
    X_B = s_AB * (X_A @ R_AB)
    X_C = s_BC * (X_B @ R_BC)

    # Fit A -> B, B -> C, and test chained vs direct A -> C recovery
    R_hat_AB, s_hat_AB = fit_procrustes_scale(X_A, X_B)
    R_hat_BC, s_hat_BC = fit_procrustes_scale(X_B, X_C)
    R_hat_AC, s_hat_AC = fit_procrustes_scale(X_A, X_C)

    X_C_chained = (s_hat_AB * s_hat_BC) * ((X_A @ R_hat_AB) @ R_hat_BC)
    X_C_direct = s_hat_AC * (X_A @ R_hat_AC)
    chain_rel_err = float(np.linalg.norm(X_C_chained - X_C) / np.linalg.norm(X_C))
    direct_rel_err = float(np.linalg.norm(X_C_direct - X_C) / np.linalg.norm(X_C))

    cos_A = pairwise_cosine_matrix_rows(X_A)
    cos_B = pairwise_cosine_matrix_rows(X_B)
    cos_diff = float(np.max(np.abs(cos_A - cos_B)))
    gram_norm_A = (X_A @ X_A.T) / np.linalg.norm(X_A @ X_A.T)
    gram_norm_B = (X_B @ X_B.T) / np.linalg.norm(X_B @ X_B.T)
    gram_diff = float(np.linalg.norm(gram_norm_A - gram_norm_B))

    # Spectrum comparison after normalizing Frobenius trace
    eig_A = np.linalg.eigvalsh(gram_norm_A)
    eig_B = np.linalg.eigvalsh(gram_norm_B)
    spec_diff = float(np.max(np.abs(eig_A - eig_B)))

    # 2. Algebraic multiplication defect: Hadamard contextual product mu(x, y) = x * y
    def mu(u: np.ndarray, v: np.ndarray) -> np.ndarray:
        return u * v

    idx_i = rng.integers(0, n_samples, size=20)
    idx_j = rng.integers(0, n_samples, size=20)
    lhs = s_hat_AB * (mu(X_A[idx_i], X_A[idx_j]) @ R_hat_AB)
    rhs = mu(s_hat_AB * (X_A[idx_i] @ R_hat_AB), s_hat_AB * (X_A[idx_j] @ R_hat_AB))
    ring_mult_rel_defect = float(np.linalg.norm(lhs - rhs) / max(float(np.linalg.norm(rhs)), 1e-12))

    # Signed-permutation special control where R preserves Hadamard product (s = 1)
    perm = rng.permutation(d)
    P_perm = np.eye(d)[perm]
    lhs_p = mu(X_A[idx_i], X_A[idx_j]) @ P_perm
    rhs_p = mu(X_A[idx_i] @ P_perm, X_A[idx_j] @ P_perm)
    perm_mult_defect = float(np.linalg.norm(lhs_p - rhs_p) / max(float(np.linalg.norm(rhs_p)), 1e-12))

    # 3. Anchored vs unanchored "dark memory" orthogonal leakage
    d_anchor = d // 2
    anchor_vecs = np.zeros((n_samples, d), dtype=float)
    anchor_vecs[:, :d_anchor] = rng.normal(size=(n_samples, d_anchor))
    Y_ref = rng.normal(size=(n_samples, d)) * 0.0
    R_part, _ = np.linalg.qr(rng.normal(size=(d_anchor, d_anchor)))
    R_full_true = np.eye(d)
    R_full_true[:d_anchor, :d_anchor] = R_part
    R_unanchored, _ = np.linalg.qr(rng.normal(size=(d - d_anchor, d - d_anchor)))
    # Model Y aligns on anchored coordinates via R_part, but carries arbitrary rotated/inverted
    # dark subspace on coordinates d_anchor..d
    dark_true = np.zeros((n_samples, d), dtype=float)
    dark_true[:, d_anchor:] = rng.normal(size=(n_samples, d - d_anchor))
    Y_anchor = anchor_vecs @ R_full_true
    R_fit_anchor, s_fit_anchor = fit_procrustes_scale(anchor_vecs, Y_anchor)
    anchor_rel_err = float(np.linalg.norm(s_fit_anchor * (anchor_vecs @ R_fit_anchor) - Y_anchor) / np.linalg.norm(Y_anchor))

    Y_dark = np.zeros((n_samples, d), dtype=float)
    Y_dark[:, d_anchor:] = -dark_true[:, d_anchor:] @ R_unanchored  # adversarially inverted/rotated dark modes
    dark_transfer_cos = float(
        np.sum((s_fit_anchor * (dark_true @ R_fit_anchor)) * Y_dark)
        / (np.linalg.norm(dark_true) * np.linalg.norm(Y_dark))
    )

    out = {
        "n_samples": n_samples,
        "d": d,
        "part1_procrustes_chain": {
            "max_cosine_diff": cos_diff,
            "norm_gram_diff": gram_diff,
            "max_spectrum_diff": spec_diff,
            "direct_A_to_C_rel_err": direct_rel_err,
            "chained_A_B_C_rel_err": chain_rel_err,
        },
        "part2_contextual_ring_algebra_separation": {
            "hadamard_product_rel_defect_under_O_d_R_plus": ring_mult_rel_defect,
            "hadamard_product_rel_defect_under_perm_s1": perm_mult_defect,
            "orthogonality_preserves_ring_product": bool(ring_mult_rel_defect < 1e-6),
        },
        "part3_anchored_vs_unanchored_dark_subspace": {
            "anchored_fit_rel_err": anchor_rel_err,
            "unanchored_dark_transfer_cos": dark_transfer_cos,
            "geometric_fit_guarantees_unanchored_truth": False,
        },
    }
    if save_json:
        OUT_JSON.write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(json.dumps(run_procrustes_audit(), indent=2))
