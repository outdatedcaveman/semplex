"""Kubo-Ando operator geometric mean, reverse-lumpability, and Blackwell order witnesses.

Addresses three distilled Knowledge Graph findings in Semplex (2026-12-24):
- open_question_about #235: connecting G to a semantic quotient requires reverse-lumpability /
  adjoint-invariance, not merely forward lumpability.
- contradicts #278 (Petz): quantum/operator monotone metrics are not unique; W_c + W_o mixes a
  contravariant (2,0)-tensor (W_c) with a covariant (0,2)-tensor (W_o) under non-orthogonal
  coordinate changes S, whereas W_c^{-1} # W_o transforms covariantly as a genuine metric tensor.
- contradicts #279 (Blackwell): Blackwell informativeness is a partial order, so no single scalar
  currency (e.g. mutual information / capacity) faithfully orders all observation channels.

Pure NumPy, stdlib-only otherwise. Deterministic.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


def _sym(A: np.ndarray) -> np.ndarray:
    A = np.asarray(A, dtype=np.float64)
    return 0.5 * (A + A.T)


def _spd_power(A: np.ndarray, p: float, eps: float = 1e-12) -> np.ndarray:
    A = _sym(A)
    vals, vecs = np.linalg.eigh(A)
    if np.min(vals) <= 0:
        vals = np.maximum(vals, eps)
    return (vecs * (vals ** p)) @ vecs.T


def kubo_ando_geometric_mean(A: np.ndarray, B: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    """Compute the Kubo-Ando operator geometric mean A # B = A^{1/2} (A^{-1/2} B A^{-1/2})^{1/2} A^{1/2}.

    Inputs A, B must be symmetric PSD matrices of equal shape. If A is strictly PD above eps,
    no diagonal shift is applied so congruence equivariance holds to machine precision.
    """
    A_s = _sym(A)
    B_s = _sym(B)
    if A_s.shape != B_s.shape or A_s.ndim != 2 or A_s.shape[0] != A_s.shape[1]:
        raise ValueError(f"Expected equal square matrices, got {A_s.shape} and {B_s.shape}")
    vals_a, vecs_a = np.linalg.eigh(A_s)
    if np.min(vals_a) <= eps:
        vals_a = np.maximum(vals_a, eps)
    a_half = (vecs_a * np.sqrt(vals_a)) @ vecs_a.T
    a_inv_half = (vecs_a / np.sqrt(vals_a)) @ vecs_a.T
    inner = _sym(a_inv_half @ B_s @ a_inv_half)
    inner_half = _spd_power(inner, 0.5, eps=0.0)
    return _sym(a_half @ inner_half @ a_half)


def verify_tensor_congruence_equivariance(
    W_c: np.ndarray,
    W_o: np.ndarray,
    S: np.ndarray,
) -> dict[str, float]:
    """Compare coordinate-change behavior under invertible state transform x' = S x.

    Under x' = S x:
      - Controllability transforms as W_c' = S W_c S^T   (so (W_c')^{-1} = S^{-T} W_c^{-1} S^{-1}).
      - Observability transforms as   W_o' = S^{-T} W_o S^{-1}.

    Returns relative Frobenius errors for:
      - kubo_ando_covariant_rel_err: ||(W_c')^{-1} # W_o' - S^{-T} (W_c^{-1} # W_o) S^{-1}|| / ||...||
      - gram_sum_rel_err:            ||(W_c' + W_o') - S^{-T} (W_c + W_o) S^{-1}|| / ||...||
      - hankel_spectrum_rel_err:     ||eig(W_c' W_o') - eig(W_c W_o)|| / ||eig(W_c W_o)||
    """
    S = np.asarray(S, dtype=np.float64)
    S_inv_T = np.linalg.inv(S).T
    Wc_p = _sym(S @ W_c @ S.T)
    Wo_p = _sym(S_inv_T @ W_o @ S_inv_T.T)

    P = np.linalg.inv(_sym(W_c))
    P_p = np.linalg.inv(Wc_p)

    gm_orig = kubo_ando_geometric_mean(P, W_o)
    gm_prime = kubo_ando_geometric_mean(P_p, Wo_p)
    gm_expected = _sym(S_inv_T @ gm_orig @ S_inv_T.T)

    sum_orig = _sym(W_c + W_o)
    sum_prime = _sym(Wc_p + Wo_p)
    sum_expected_cov = _sym(S_inv_T @ sum_orig @ S_inv_T.T)
    sum_expected_con = _sym(S @ sum_orig @ S.T)

    eig_orig = np.sort(np.real(np.linalg.eigvals(W_c @ W_o)))
    eig_prime = np.sort(np.real(np.linalg.eigvals(Wc_p @ Wo_p)))

    def _rel(a: np.ndarray, b: np.ndarray) -> float:
        denom = max(float(np.linalg.norm(b)), 1e-15)
        return float(np.linalg.norm(a - b) / denom)

    return {
        "kubo_ando_covariant_rel_err": _rel(gm_prime, gm_expected),
        "gram_sum_covariant_rel_err": _rel(sum_prime, sum_expected_cov),
        "gram_sum_contravariant_rel_err": _rel(sum_prime, sum_expected_con),
        "hankel_spectrum_rel_err": _rel(eig_prime, eig_orig),
        "orthogonality_defect": float(np.linalg.norm(S.T @ S - np.eye(S.shape[0]))),
    }


def finite_horizon_gramians(
    T: np.ndarray, B: np.ndarray, C: np.ndarray, horizon: int = 8
) -> tuple[np.ndarray, np.ndarray]:
    """Compute finite-horizon controllability W_c and observability W_o Gramians."""
    T = np.asarray(T, dtype=np.float64)
    B = np.asarray(B, dtype=np.float64)
    C = np.asarray(C, dtype=np.float64)
    n = T.shape[0]
    W_c = np.zeros((n, n), dtype=np.float64)
    W_o = np.zeros((n, n), dtype=np.float64)
    Tk = np.eye(n, dtype=np.float64)
    for _ in range(horizon):
        W_c += Tk @ (B @ B.T) @ Tk.T
        W_o += Tk.T @ (C.T @ C) @ Tk
        Tk = Tk @ T
    return _sym(W_c), _sym(W_o)


@dataclass(frozen=True)
class LumpabilityAudit:
    name: str
    forward_lumpability_residual: float
    adjoint_invariance_residual: float
    wo_commutator_norm: float
    wc_commutator_norm: float
    sum_commutator_norm: float


def _audit_chain(name: str, T: np.ndarray, P_Q: np.ndarray, horizon: int = 8) -> LumpabilityAudit:
    I = np.eye(T.shape[0], dtype=np.float64)
    fwd_res = float(np.linalg.norm((I - P_Q) @ T @ P_Q))
    adj_res = float(np.linalg.norm((I - P_Q) @ T.T @ P_Q))
    # Quotient-aligned input and readout: both columns lie strictly in im(P_Q)
    B = np.array([[1.0 / np.sqrt(2.0), 0.0], [1.0 / np.sqrt(2.0), 0.0], [0.0, 1.0]])
    C = np.array([[1.0 / np.sqrt(2.0), 1.0 / np.sqrt(2.0), 0.0]])
    W_c, W_o = finite_horizon_gramians(T, B, C, horizon=horizon)
    comm_c = float(np.linalg.norm(P_Q @ W_c - W_c @ P_Q))
    comm_o = float(np.linalg.norm(P_Q @ W_o - W_o @ P_Q))
    comm_s = float(np.linalg.norm(P_Q @ (W_c + W_o) - (W_c + W_o) @ P_Q))
    return LumpabilityAudit(
        name=name,
        forward_lumpability_residual=fwd_res,
        adjoint_invariance_residual=adj_res,
        wo_commutator_norm=comm_o,
        wc_commutator_norm=comm_c,
        sum_commutator_norm=comm_s,
    )


def reverse_lumpability_obstruction_witness(horizon: int = 8) -> dict[str, LumpabilityAudit]:
    """Contrast a forward-lumpable non-adjoint-invariant chain vs an adjoint-invariant chain.

    Quotient Q = {{0, 1}, {2}} with orthogonal projection P_Q onto block-constant vectors.
    """
    P_Q = np.array([
        [0.5, 0.5, 0.0],
        [0.5, 0.5, 0.0],
        [0.0, 0.0, 1.0],
    ], dtype=np.float64)

    # Row sums into {0,1} are 0.8 for both rows 0 and 1 -> forward lumpable.
    # Transitions from state 2 into {0,1} are (0.9, 0.1) -> adjoint-invariance breaks!
    T_fwd_only = np.array([
        [0.7, 0.1, 0.2],
        [0.3, 0.5, 0.2],
        [0.9, 0.1, 0.0],
    ], dtype=np.float64)

    # Forward lumpable AND adjoint-invariant (symmetric within/from block {0,1}).
    T_adjoint_inv = np.array([
        [0.6, 0.2, 0.2],
        [0.2, 0.6, 0.2],
        [0.5, 0.5, 0.0],
    ], dtype=np.float64)

    return {
        "forward_only": _audit_chain("forward_lumpable_only", T_fwd_only, P_Q, horizon=horizon),
        "adjoint_invariant": _audit_chain("forward_and_adjoint_invariant", T_adjoint_inv, P_Q, horizon=horizon),
    }


def _binary_entropy(p: float) -> float:
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return float(-(p * np.log2(p) + (1.0 - p) * np.log2(1.0 - p)))


def bayes_risk(channel: np.ndarray, prior: np.ndarray, loss: np.ndarray) -> float:
    """Exact minimum Bayes risk for channel K[state, outcome], prior pi[state], loss L[action, state]."""
    K = np.asarray(channel, dtype=np.float64)
    pi = np.asarray(prior, dtype=np.float64)
    L = np.asarray(loss, dtype=np.float64)
    # Joint P(state, outcome) = pi[:, None] * K
    joint = pi[:, None] * K
    total_risk = 0.0
    for y in range(K.shape[1]):
        p_y = joint[:, y]
        if p_y.sum() <= 0.0:
            continue
        # Expected loss of each action given outcome y, summed over P(y)
        total_risk += float(np.min(L @ p_y))
    return total_risk


def _can_garble_bsc_to_bec(p_bsc: float, e_bec: float, tol: float = 1e-12) -> tuple[bool, str]:
    """Exact feasibility check for row-stochastic M (2x3) satisfying K_BSC @ M = K_BEC.

    Column 2 requires (1-p)*M[0,2] + p*M[1,2] = 0 with M >= 0, which forces M[0,2]=M[1,2]=0
    for p in (0, 1), contradicting p*M[0,2] + (1-p)*M[1,2] = 1 - e > 0.
    """
    if 0.0 < p_bsc < 1.0 and (1.0 - e_bec) > tol:
        return False, (
            f"zero-entry contradiction on outcome 2: (1-p)M02+pM12=0 forces M02=M12=0, "
            f"incompatible with pM02+(1-p)M12={1.0 - e_bec:.4f}"
        )
    return True, "degenerate boundary parameters"


def _can_garble_bec_to_bsc(e_bec: float, p_bsc: float, tol: float = 1e-12) -> tuple[bool, str]:
    """Exact feasibility check for row-stochastic M' (3x2) satisfying K_BEC @ M' = K_BSC.

    For rows [a, 1-a], [b, 1-b], [c, 1-c] in [0,1]:
      (1-e)a + eb = 1-p  and  eb + (1-e)c = p
      => (1-e)(a - c) = 1 - 2p  => a - c = (1 - 2p) / (1 - e).
    Feasible iff |1 - 2p| / (1 - e) <= 1 (equivalently p >= e/2 for p <= 0.5).
    """
    if e_bec >= 1.0 - tol:
        feasible = abs(p_bsc - 0.5) <= tol
        return feasible, "total erasure channel"
    req_diff = abs(1.0 - 2.0 * p_bsc) / (1.0 - e_bec)
    if req_diff > 1.0 + tol:
        return False, f"requires |a - c| = {req_diff:.4f} > 1 for M' entries in [0, 1]"
    return True, f"feasible with |a - c| = {req_diff:.4f} <= 1"


def blackwell_incomparability_witness(p_bsc: float = 0.2, e_bec: float = 0.6) -> dict[str, object]:
    """Constructive witness that BSC(0.2) and BEC(0.6) are Blackwell-incomparable.

    Demonstrates why no scalar currency (including Shannon capacity) respects Blackwell order:
    C(BEC(0.6)) = 0.400 > C(BSC(0.2)) = 0.278, yet BSC(0.2) strictly beats BEC(0.6) on 0-1
    classification while BEC(0.6) strictly beats BSC(0.2) on high-precision abstention.
    """
    K_bsc = np.array([[1.0 - p_bsc, p_bsc], [p_bsc, 1.0 - p_bsc]], dtype=np.float64)
    K_bec = np.array([[1.0 - e_bec, e_bec, 0.0], [0.0, e_bec, 1.0 - e_bec]], dtype=np.float64)
    prior = np.array([0.5, 0.5], dtype=np.float64)

    # Task 1: symmetric 0-1 classification (actions: guess 0, guess 1)
    L_cls = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=np.float64)
    # Task 2: high-precision abstention (actions: guess 0, guess 1, abstain with loss 0.15)
    L_abs = np.array([[0.0, 1.0], [1.0, 0.0], [0.15, 0.15]], dtype=np.float64)

    bsc_to_bec, r1 = _can_garble_bsc_to_bec(p_bsc, e_bec)
    bec_to_bsc, r2 = _can_garble_bec_to_bsc(e_bec, p_bsc)

    r_cls_bsc = bayes_risk(K_bsc, prior, L_cls)
    r_cls_bec = bayes_risk(K_bec, prior, L_cls)
    r_abs_bsc = bayes_risk(K_bsc, prior, L_abs)
    r_abs_bec = bayes_risk(K_bec, prior, L_abs)

    return {
        "p_bsc": p_bsc,
        "e_bec": e_bec,
        "capacity_bsc_bits": 1.0 - _binary_entropy(p_bsc),
        "capacity_bec_bits": 1.0 - e_bec,
        "bsc_garbles_to_bec": bsc_to_bec,
        "bsc_to_bec_reason": r1,
        "bec_garbles_to_bsc": bec_to_bsc,
        "bec_to_bsc_reason": r2,
        "task_classification_risk_bsc": r_cls_bsc,
        "task_classification_risk_bec": r_cls_bec,
        "task_abstention_risk_bsc": r_abs_bsc,
        "task_abstention_risk_bec": r_abs_bec,
        "bsc_strictly_better_on_classification": r_cls_bsc < r_cls_bec - 1e-12,
        "bec_strictly_better_on_abstention": r_abs_bec < r_abs_bsc - 1e-12,
    }
