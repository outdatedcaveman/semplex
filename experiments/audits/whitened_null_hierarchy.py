"""WP-2: PR #12 Multi-Null Hierarchy (N0-N6), Regularized Whitening Profile,
O(r^2) Rank-1 Cholesky Whitened Operator Update ("It Cancels"), and Halpern Contraction.

Implements:
  1. Exact O(r^2) rank-1 Cholesky update for whitened operators A_w = L^{-1} M L^{-T}
     when whitening covariance S = L L^T undergoes rank-1 update S' = S + v v^T, verifying
     algebraic cancellation of intermediate L factors without O(r^3) Cholesky recomputation.
  2. Multi-null hierarchy N0-N6 on all 12 PR #12 monoids against WcWo and G(lambda_0).
  3. Preregistered regularized whitening robustness profile across lambda in {1e-1, 1e-2, 1e-3, 1e-4}.
  4. Compact Halpern fixed-point spectral/row-norm contraction test (after tmpethick/sparrow).

Run:
  python -m experiments.audits.whitened_null_hierarchy
"""

from __future__ import annotations

import json
import pathlib
import time

import numpy as np

from experiments.audits.spike99_candidate_audit import (
    centred_subspace_basis,
    cos_mat,
    null_a_gaussian_draws,
    null_b_rotation_draws,
    null_c_diagonal_draws,
)

ROOT = pathlib.Path(__file__).resolve().parents[2]
PRED_PATH = ROOT / "experiments" / "results" / "master_principle_predictions.json"
OUT_JSON = ROOT / "experiments" / "results" / "whitened_null_hierarchy.json"


def rank1_identity_cholesky_factors(p: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Closed-form O(r) partial sums generating Cholesky K of I + p p^T (K K^T = I + p p^T).

    Returns (s, d_diag) where:
      s[i] = 1 + sum_{j < i} p[j]^2
      d_diag[i] = sqrt(s[i+1] / s[i])
      K[i, i] = d_diag[i],  K[i, j] = p[i] * p[j] / sqrt(s[j] * s[j+1]) for i > j.
    Because K is rank-1 semiseparable below the diagonal, applying K^{-1} takes strictly O(r)
    per vector and O(r^2) per r x r matrix without inverting K explicitly.
    """
    p = np.asarray(p, dtype=float)
    r = len(p)
    s = np.empty(r + 1, dtype=float)
    s[0] = 1.0
    for i in range(r):
        s[i + 1] = s[i] + p[i] * p[i]
    d_diag = np.sqrt(s[1:] / s[:-1])
    return s, d_diag


def apply_k_inv_left(p: np.ndarray, s: np.ndarray, d_diag: np.ndarray, B: np.ndarray) -> np.ndarray:
    """Solve K X = B in strictly O(r^2) operations using rank-1 running state accumulation."""
    r, ncols = B.shape
    X = np.empty_like(B, dtype=float)
    acc = np.zeros(ncols, dtype=float)
    for i in range(r):
        denom = float(np.sqrt(s[i] * s[i + 1]))
        rhs = B[i] - p[i] * acc
        X[i] = rhs / d_diag[i]
        acc += (p[i] / denom) * X[i]
    return X


def apply_k_mul_left(p: np.ndarray, s: np.ndarray, d_diag: np.ndarray, B: np.ndarray) -> np.ndarray:
    """Compute K B in strictly O(r^2) operations without materializing dense r x r K."""
    r, ncols = B.shape
    Y = np.empty_like(B, dtype=float)
    acc = np.zeros(ncols, dtype=float)
    for i in range(r):
        denom = float(np.sqrt(s[i] * s[i + 1]))
        Y[i] = d_diag[i] * B[i] + p[i] * acc
        acc += (p[i] / denom) * B[i]
    return Y


def forward_sub_lower(L: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Solve L p = v for lower-triangular L in O(r^2)."""
    r = L.shape[0]
    p = np.empty(r, dtype=float)
    for i in range(r):
        rhs = v[i] - (float(np.dot(L[i, :i], p[:i])) if i > 0 else 0.0)
        p[i] = rhs / L[i, i]
    return p


def it_cancels_rank1_whitened_update(
    L: np.ndarray,
    A_w: np.ndarray,
    v: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """O(r^2) rank-1 Cholesky update for whitened operator A_w = L^{-1} M L^{-T}.

    Under covariance perturbation S' = L L^T + v v^T = L' L'^T:
      1. Solve L p = v in O(r^2) -> S' = L (I + p p^T) L^T = (L K)(L K)^T.
      2. Update L' = L K = (K^T L^T)^T in O(r^2) via running rank-1 accumulation.
      3. Update A_w' = L'^{-1} M L'^{-T} = K^{-1} A_w K^{-T} in strictly O(r^2) via
         two triangular rank-1 sweeps, cancelling L completely without touching M or O(r^3) inv.
    """
    p = forward_sub_lower(L, v)
    s, d_diag = rank1_identity_cholesky_factors(p)
    # L' = (K^T L^T)^T -> compute K^T on columns of L^T? Wait: (L K)^T = K^T L^T,
    # whereas L K applies K on the RIGHT of L (or equivalently K^T on left of L^T).
    # Note: K[i, j] = p[i]*p[j]/sqrt(s[j]*s[j+1]) for j < i, so (L K)[:, j] accumulates cleanly!
    r = L.shape[0]
    L_new = np.empty_like(L, dtype=float)
    tail = np.zeros(r, dtype=float)
    for j in range(r - 1, -1, -1):
        denom = float(np.sqrt(s[j] * s[j + 1]))
        L_new[:, j] = L[:, j] * d_diag[j] + (p[j] / denom) * tail
        if j > 0:
            tail += p[j] * L[:, j]
    L_new[np.triu_indices(r, k=1)] = 0.0

    half = apply_k_inv_left(p, s, d_diag, A_w)
    A_w_new = apply_k_inv_left(p, s, d_diag, half.T).T
    return L_new, 0.5 * (A_w_new + A_w_new.T)


def benchmark_it_cancels(dims: tuple[int, ...] = (16, 32, 64, 128), seed: int = 7) -> list[dict]:
    """Compare O(r^2) it_cancels update vs naive O(r^3) Cholesky + solve."""
    rng = np.random.default_rng(seed)
    rows = []
    for r in dims:
        B = rng.normal(size=(r, r))
        S = B @ B.T + np.eye(r)
        M_base = rng.normal(size=(r, r))
        M = M_base @ M_base.T
        v = rng.normal(size=r) * 0.5

        L = np.linalg.cholesky(S)
        invL_M = np.linalg.solve(L, M)
        A_w = np.linalg.solve(L, invL_M.T).T

        t0 = time.perf_counter()
        S_ref = S + np.outer(v, v)
        L_ref = np.linalg.cholesky(S_ref)
        invL_M_ref = np.linalg.solve(L_ref, M)
        A_w_ref = np.linalg.solve(L_ref, invL_M_ref.T).T
        t_naive = time.perf_counter() - t0

        t1 = time.perf_counter()
        L_fast, A_w_fast = it_cancels_rank1_whitened_update(L, A_w, v)
        t_fast = time.perf_counter() - t1

        err_L = float(np.linalg.norm(L_fast - L_ref) / np.linalg.norm(L_ref))
        err_Aw = float(np.linalg.norm(A_w_fast - A_w_ref) / np.linalg.norm(A_w_ref))
        rows.append({
            "r": r,
            "rel_err_L": err_L,
            "rel_err_Aw": err_Aw,
            "t_naive_ms": float(t_naive * 1e3),
            "t_fast_ms": float(t_fast * 1e3),
        })
    return rows


def effective_rank(A_sub: np.ndarray) -> float:
    """Roy-Vetterli Shannon effective rank of PSD matrix A_sub."""
    eigs = np.maximum(np.linalg.eigvalsh(0.5 * (A_sub + A_sub.T)), 0.0)
    tot = float(np.sum(eigs))
    if tot < 1e-12:
        return 1.0
    p = eigs / tot
    p_pos = p[p > 1e-12]
    H = float(-np.sum(p_pos * np.log(p_pos)))
    return float(np.exp(H))


def regularized_whiten(A: np.ndarray, cov: np.ndarray, lam: float) -> np.ndarray:
    """Apply symmetric regularized whitening W_lam A W_lam where W_lam = U (Lambda + lam I)^{-1/2} U^T."""
    cov_sym = 0.5 * (cov + cov.T)
    eigs, U = np.linalg.eigh(cov_sym)
    eigs = np.maximum(eigs, 0.0)
    W_lam = (U * (1.0 / np.sqrt(eigs + lam))[None, :]) @ U.T
    out = W_lam @ (0.5 * (A + A.T)) @ W_lam
    return 0.5 * (out + out.T)


def null_n4_fixed_eigenvectors(
    target: np.ndarray,
    pi: np.ndarray,
    draws: int = 2000,
    seed: int = 44,
) -> np.ndarray:
    """Null N4: preserve eigenvectors of target inside im(P_perp), randomly permute its eigenvalues."""
    _, _, Q0 = centred_subspace_basis(pi)
    d = Q0.shape[1]
    T_sub = Q0.T @ (0.5 * (target + target.T)) @ Q0
    eigs, V = np.linalg.eigh(T_sub)
    nt = float(np.linalg.norm(eigs))
    if nt < 1e-12 or d == 0:
        return np.zeros(draws, dtype=float)
    rng = np.random.default_rng(seed)
    out = np.empty(draws, dtype=float)
    # Note <V diag(e_perm) V^T, V diag(e) V^T>_F = <e_perm, e>
    for i in range(draws):
        perm = rng.permutation(d)
        out[i] = float(np.dot(eigs[perm], eigs) / (nt * nt))
    return out


def null_n6_state_perm(
    target: np.ndarray,
    pi: np.ndarray,
    draws: int = 2000,
    seed: int = 46,
) -> np.ndarray:
    """Null N6: random permutations P T_sub P^T across states inside ambient centered frame."""
    m = len(pi)
    T = 0.5 * (target + target.T)
    nt = float(np.linalg.norm(T))
    if nt < 1e-12:
        return np.zeros(draws, dtype=float)
    rng = np.random.default_rng(seed)
    out = np.empty(draws, dtype=float)
    for i in range(draws):
        perm = rng.permutation(m)
        Tp = T[np.ix_(perm, perm)]
        out[i] = float(np.sum(Tp * T) / (nt * nt))
    return out


def run_null_and_whitening_audit(
    draws: int = 2000,
    seed: int = 42,
    save_json: bool = True,
) -> dict:
    """Run N0-N6 hierarchy and preregistered whitening curve over PR #12's 12 monoids."""
    preds = json.loads(PRED_PATH.read_text(encoding="utf-8"))
    monoids = preds["monoids"]
    lams = (1e-1, 1e-2, 1e-3, 1e-4)

    per_monoid = []
    for M in monoids:
        m = int(M["m"])
        pi = np.asarray(M["pi"], dtype=float)
        _, _, Q0 = centred_subspace_basis(pi)
        G = np.asarray(M["G"], dtype=float)
        WcWo = np.asarray(M["WcWo_noheat"], dtype=float)
        Wo = np.asarray(M["Wo"], dtype=float)
        o_raw = np.asarray(M["o"], dtype=float)
        O_mat = np.outer(o_raw, o_raw) if o_raw.ndim == 1 else o_raw

        T_sub = Q0.T @ (0.5 * (WcWo + WcWo.T)) @ Q0
        r_eff = max(1, int(round(effective_rank(T_sub))))

        n0 = null_a_gaussian_draws(WcWo, pi, hidden_dim=64, draws=draws, seed=seed + m)
        n1 = null_b_rotation_draws(WcWo, WcWo, pi, draws=draws, seed=seed + 100 + m)
        n2 = null_a_gaussian_draws(WcWo, pi, hidden_dim=r_eff, draws=draws, seed=seed + 200 + m)
        # N3: row-norm matched marginal weighted null (match row norms of Q0 @ sqrt(T_sub))
        row_norms = np.sqrt(np.maximum(np.diag(WcWo), 1e-12))
        rng = np.random.default_rng(seed + 300 + m)
        n3 = np.empty(draws, dtype=float)
        norm_t = max(float(np.linalg.norm(WcWo)), 1e-12)
        Pperp = Q0 @ Q0.T
        for i in range(draws):
            Z = rng.normal(size=(m, 64))
            Z = Z / np.maximum(np.linalg.norm(Z, axis=1, keepdims=True), 1e-12)
            X = Pperp @ (row_norms[:, None] * Z)
            Gn = X @ X.T
            n3[i] = float(np.sum(Gn * WcWo) / (max(float(np.linalg.norm(Gn)), 1e-12) * norm_t))

        n4 = null_n4_fixed_eigenvectors(WcWo, pi, draws=draws, seed=seed + 400 + m)
        n5 = null_c_diagonal_draws(WcWo, WcWo, pi, draws=draws, seed=seed + 500 + m)
        n6 = null_n6_state_perm(WcWo, pi, draws=draws, seed=seed + 600 + m)

        null_summary = {}
        for name, arr in (("N0", n0), ("N1", n1), ("N2", n2), ("N3", n3), ("N4", n4), ("N5", n5), ("N6", n6)):
            null_summary[name] = {
                "median": float(np.median(arr)),
                "p95": float(np.percentile(arr, 95)),
            }

        # Preregistered whitening profile inside im(P_perp)
        whitening_profile = []
        G_sub = Q0.T @ G @ Q0
        WcWo_sub = Q0.T @ WcWo @ Q0
        Wo_sub = Q0.T @ Wo @ Q0
        O_sub = Q0.T @ O_mat @ Q0
        d_sub = Q0.shape[1]
        for lam in lams:
            # 1) Self-whitening by Sigma = WcWo (W_lam WcWo W_lam -> I as lam -> 0)
            w_wcwo = regularized_whiten(WcWo_sub, WcWo_sub, lam)
            w_wo = regularized_whiten(Wo_sub, WcWo_sub, lam)
            w_g = regularized_whiten(G_sub, WcWo_sub, lam)
            w_o = regularized_whiten(O_sub, WcWo_sub, lam)

            # Degenerate O(d) self-rotation (approaches 1.0 as w_wcwo -> I)
            rng_w = np.random.default_rng(seed + int(round(-np.log10(lam))) * 10 + m)
            null_w_vals = np.empty(500, dtype=float)
            nw = max(float(np.linalg.norm(w_wcwo)), 1e-12)
            for j in range(500):
                Q_rand, _ = np.linalg.qr(rng_w.normal(size=(d_sub, d_sub)))
                rot_w = Q_rand @ w_wcwo @ Q_rand.T
                null_w_vals[j] = float(np.sum(rot_w * w_wcwo) / (nw * nw))

            # Non-degenerate Whitened Null A: 64-d Gaussian centered Grams whitened by W_lam(WcWo)
            rng_na = np.random.default_rng(seed + int(round(-np.log10(lam))) * 100 + m)
            eigs_sig, U_sig = np.linalg.eigh(0.5 * (WcWo_sub + WcWo_sub.T))
            W_lam_sig = (U_sig * (1.0 / np.sqrt(np.maximum(eigs_sig, 0.0) + lam))[None, :]) @ U_sig.T
            null_wa_vals = np.empty(500, dtype=float)
            for j in range(500):
                Zg = rng_na.normal(size=(d_sub, 64))
                Gn_w = W_lam_sig @ (Zg @ Zg.T) @ W_lam_sig
                null_wa_vals[j] = cos_mat(Gn_w, w_wcwo)

            # 2) Non-degenerate Cross-Whitening by Sigma = Wo (tests Wc beyond Wo anisotropy)
            w_wcwo_by_wo = regularized_whiten(WcWo_sub, Wo_sub, lam)
            w_wo_by_wo = regularized_whiten(Wo_sub, Wo_sub, lam)
            nw_wo = max(float(np.linalg.norm(w_wcwo_by_wo)), 1e-12)
            null_wo_rot = np.empty(500, dtype=float)
            for j in range(500):
                Q_rand, _ = np.linalg.qr(rng_w.normal(size=(d_sub, d_sub)))
                rot_wo = Q_rand @ w_wcwo_by_wo @ Q_rand.T
                null_wo_rot[j] = float(np.sum(rot_wo * w_wcwo_by_wo) / (nw_wo * nw_wo))

            whitening_profile.append({
                "lam": lam,
                "cos_WcWo_Wo": cos_mat(w_wcwo, w_wo),
                "cos_WcWo_G": cos_mat(w_wcwo, w_g),
                "cos_WcWo_o": cos_mat(w_wcwo, w_o),
                "self_whitened_O_d_p95": float(np.percentile(null_w_vals, 95)),
                "whitened_null_A_median": float(np.median(null_wa_vals)),
                "whitened_null_A_p95": float(np.percentile(null_wa_vals, 95)),
                "wo_whitened_cos_WcWo_Wo": cos_mat(w_wcwo_by_wo, w_wo_by_wo),
                "wo_whitened_O_d_p95": float(np.percentile(null_wo_rot, 95)),
            })

        per_monoid.append({
            "id": M["id"],
            "m": m,
            "r_eff": r_eff,
            "raw_cos_WcWo_Wo": cos_mat(WcWo, Wo),
            "raw_cos_WcWo_G": cos_mat(WcWo, G),
            "raw_cos_WcWo_o": cos_mat(WcWo, O_mat),
            "nulls": null_summary,
            "whitening_profile": whitening_profile,
        })

    med_nulls = {
        k: {
            "median_of_medians": float(np.median([r["nulls"][k]["median"] for r in per_monoid])),
            "median_of_p95s": float(np.median([r["nulls"][k]["p95"] for r in per_monoid])),
        }
        for k in ("N0", "N1", "N2", "N3", "N4", "N5", "N6")
    }
    med_whiten = []
    for idx, lam in enumerate(lams):
        med_whiten.append({
            "lam": lam,
            "median_cos_WcWo_Wo": float(np.median([r["whitening_profile"][idx]["cos_WcWo_Wo"] for r in per_monoid])),
            "median_cos_WcWo_G": float(np.median([r["whitening_profile"][idx]["cos_WcWo_G"] for r in per_monoid])),
            "median_cos_WcWo_o": float(np.median([r["whitening_profile"][idx]["cos_WcWo_o"] for r in per_monoid])),
            "median_self_whitened_O_d_p95": float(np.median([r["whitening_profile"][idx]["self_whitened_O_d_p95"] for r in per_monoid])),
            "median_whitened_null_A_p95": float(np.median([r["whitening_profile"][idx]["whitened_null_A_p95"] for r in per_monoid])),
            "median_wo_whitened_cos_WcWo_Wo": float(np.median([r["whitening_profile"][idx]["wo_whitened_cos_WcWo_Wo"] for r in per_monoid])),
            "median_wo_whitened_O_d_p95": float(np.median([r["whitening_profile"][idx]["wo_whitened_O_d_p95"] for r in per_monoid])),
        })

    # Genuine Halpern vs Picard fixed-point contraction test (after tmpethick/sparrow, arXiv:2611.31513)
    halpern_rows = []
    rng_h = np.random.default_rng(seed + 999)
    for lip in (0.5, 0.75, 0.9, 1.15):
        dim = 16
        A_raw = rng_h.normal(size=(dim, dim))
        spec = float(np.linalg.norm(A_raw, ord=2))
        W = (lip / spec) * A_raw
        b = rng_h.normal(size=dim) * 0.25
        # True fixed point x* = (I - W)^{-1} b (exists for lip < 1)
        x_star = np.linalg.solve(np.eye(dim) - W, b) if lip < 1.0 else np.zeros(dim)
        x0 = rng_h.normal(size=dim)
        d0 = float(np.linalg.norm(x0 - x_star)) if lip < 1.0 else float(np.linalg.norm(x0))

        # 1) Standard Picard iteration x_{t+1} = W x_t + b
        x_p = x0.copy()
        max_ratio_violation = 0.0
        for t in range(1, 41):
            x_p = W @ x_p + b
            if lip < 1.0:
                err_t = float(np.linalg.norm(x_p - x_star))
                max_ratio_violation = max(max_ratio_violation, err_t - (lip ** t) * d0)
        picard_err_t40 = float(np.linalg.norm(x_p - x_star)) if lip < 1.0 else float(np.linalg.norm(x_p))

        # 2) True Halpern iteration x_{t+1} = (1/(t+2)) x0 + (1 - 1/(t+2)) (W x_t + b)
        x_h = x0.copy()
        halpern_err_t40 = 0.0
        for t in range(200):
            alpha_t = 1.0 / (t + 2.0)
            Fx = np.tanh(W @ x_h + b) if lip >= 1.0 else (W @ x_h + b)
            x_h = alpha_t * x0 + (1.0 - alpha_t) * Fx
            if t == 39:
                halpern_err_t40 = float(np.linalg.norm(x_h - x_star)) if lip < 1.0 else float(np.linalg.norm(x_h))
        halpern_err_t200 = float(np.linalg.norm(x_h - x_star)) if lip < 1.0 else float(np.linalg.norm(x_h))

        halpern_rows.append({
            "spectral_norm": lip,
            "d0": d0,
            "picard_err_t40": picard_err_t40,
            "max_lipschitz_bound_violation": max_ratio_violation,
            "picard_contracted": bool(lip < 1.0 and picard_err_t40 < 1e-2 * d0),
            "halpern_err_t40": halpern_err_t40,
            "halpern_err_t200": halpern_err_t200,
            "halpern_contracted": bool(lip < 1.0 and halpern_err_t200 < 0.05 * d0),
        })

    cholesky_bench = benchmark_it_cancels()
    out = {
        "n_monoids": len(monoids),
        "draws": draws,
        "summary_null_hierarchy": med_nulls,
        "summary_whitening_profile": med_whiten,
        "cholesky_it_cancels_benchmark": cholesky_bench,
        "sparrow_halpern_contraction": halpern_rows,
        "per_monoid": per_monoid,
    }
    if save_json:
        OUT_JSON.write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_null_and_whitening_audit()
    print(json.dumps({
        "summary_null_hierarchy": res["summary_null_hierarchy"],
        "summary_whitening_profile": res["summary_whitening_profile"],
        "cholesky_it_cancels_benchmark": res["cholesky_it_cancels_benchmark"],
        "sparrow_halpern_contraction": res["sparrow_halpern_contraction"],
    }, indent=2))
