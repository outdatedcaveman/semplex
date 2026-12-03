"""Spike 105 margin primitives for compiled depth-2 threshold circuits.

This module deliberately separates three estimands:
  * potential_margin: unrestricted affine L2 readout on fixed hidden features;
  * admissible_margin: best among the compiler's explicitly supplied output gates;
  * realized_margin: margin of one serialized witness.

All hard-margin solvers operate on the supplied care set only.  The
parameter_metric P defines ||w||_P^2 = w.T @ P @ w; under H -> H A,
P must be transported to A.T @ P @ A.  No held-out labels are accepted.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np
from scipy.optimize import minimize


@dataclass(frozen=True)
class MarginResult:
    separable: bool
    gamma: float
    primal_norm_sq: float
    dual_objective: float
    predictions: np.ndarray
    support: np.ndarray
    solver_success: bool
    message: str
    bias: float = 0.0
    dual_alpha: np.ndarray | None = None


def _validate_xy(H: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    H = np.asarray(H, dtype=float)
    y = np.asarray(y, dtype=int).reshape(-1)
    if H.ndim != 2 or H.shape[0] != y.size or y.size < 2:
        raise ValueError("H must be (n_samples, n_features) and match y")
    if not np.isin(y, (-1, 1)).all() or np.unique(y).size != 2:
        raise ValueError("y must contain both classes encoded as -1/+1")
    if not np.isfinite(H).all():
        raise ValueError("H must be finite")
    return H, y


def quotient_gram(H: np.ndarray, parameter_metric: np.ndarray | None = None) -> np.ndarray:
    """Return H P^{-1} H.T for SPD P; identity metric is used by default."""
    H = np.asarray(H, dtype=float)
    if H.ndim != 2 or not np.isfinite(H).all():
        raise ValueError("H must be a finite matrix")
    k = H.shape[1]
    P = np.eye(k) if parameter_metric is None else np.asarray(parameter_metric, dtype=float)
    if P.shape != (k, k) or not np.allclose(P, P.T, atol=1e-12, rtol=1e-12):
        raise ValueError("parameter_metric must be symmetric with shape (k,k)")
    try:
        np.linalg.cholesky(P)
        solved = np.linalg.solve(P, H.T)
    except np.linalg.LinAlgError as exc:
        raise ValueError("parameter_metric must be positive definite") from exc
    return H @ solved


def hard_margin_from_gram(K: np.ndarray, y: np.ndarray, *, tol: float = 1e-10) -> MarginResult:
    """Solve the affine hard-margin SVM dual on a PSD Gram matrix.

    Dual: max 1'alpha - .5 alpha'[(yy') .* K]alpha,
    alpha >= 0, y'alpha = 0.  gamma = 1/sqrt(alpha'Qalpha).
    A failed/nonseparable optimization is reported, never silently regularized.
    """
    K = np.asarray(K, dtype=float)
    y = np.asarray(y, dtype=int).reshape(-1)
    n = y.size
    if K.shape != (n, n) or not np.isfinite(K).all():
        raise ValueError("K must be a finite square Gram matrix matching y")
    if not np.allclose(K, K.T, atol=1e-9, rtol=1e-9):
        raise ValueError("K must be symmetric")
    if float(np.linalg.eigvalsh(0.5 * (K + K.T)).min()) < -1e-8:
        raise ValueError("K must be positive semidefinite")
    if np.unique(y).size != 2 or not np.isin(y, (-1, 1)).all():
        raise ValueError("y must contain both classes encoded as -1/+1")
    Q = (y[:, None] * y[None, :]) * K
    Q = 0.5 * (Q + Q.T)
    # A small positive initialization satisfying y.T alpha = 0.
    pos = np.flatnonzero(y == 1)
    neg = np.flatnonzero(y == -1)
    a0 = np.zeros(n, dtype=float)
    a0[pos] = 1.0 / len(pos)
    a0[neg] = 1.0 / len(neg)
    result = minimize(
        fun=lambda a: 0.5 * float(a @ Q @ a) - float(a.sum()),
        x0=a0,
        jac=lambda a: Q @ a - 1.0,
        method="SLSQP",
        bounds=[(0.0, None)] * n,
        constraints=[{"type": "eq", "fun": lambda a: float(y @ a),
                      "jac": lambda a: y.astype(float)}],
        options={"ftol": tol, "maxiter": 5000, "disp": False},
    )
    raw_alpha = np.asarray(result.x, dtype=float)
    alpha = np.maximum(raw_alpha, 0.0)
    qnorm = float(alpha @ Q @ alpha)
    # Reject numerical "solutions" with a material dual feasibility/KKT defect.
    eq_err = abs(float(y @ alpha))
    dual_obj = float(alpha.sum() - 0.5 * qnorm)
    duality_gap = qnorm - float(alpha.sum())
    if (not result.success or qnorm <= 0 or eq_err > 1e-7
            or np.min(raw_alpha) < -1e-8 or abs(duality_gap) > 2e-5):
        return MarginResult(False, 0.0, float("inf"), dual_obj,
                            np.zeros(n, dtype=int), alpha > 1e-8,
                            bool(result.success), str(result.message), 0.0, alpha.copy())
    gamma = 1.0 / np.sqrt(qnorm)
    scores = K @ (alpha * y)
    sv = alpha > max(1e-8, 1e-7 * alpha.max())
    # Recover unregularized intercept from support vectors; median is robust to
    # tiny solver residuals. Verify every care margin before accepting.
    b = float(np.median(y[sv] - scores[sv]))
    margins = y * (scores + b)
    if np.min(margins) < 1.0 - 2e-5:
        return MarginResult(False, 0.0, float("inf"), dual_obj,
                            np.zeros(n, dtype=int), sv, bool(result.success),
                            "dual candidate failed primal margin feasibility", b, alpha.copy())
    return MarginResult(True, float(gamma), qnorm, dual_obj,
                        np.where(scores + b >= 0.0, 1, -1), sv,
                        bool(result.success), str(result.message), b, alpha.copy())



def hard_margin_primal(H: np.ndarray, y: np.ndarray,
                       parameter_metric: np.ndarray | None = None,
                       *, tol: float = 1e-10) -> dict:
    """Independent primal hard-margin solve, including a phase-I LP feasibility check."""
    H, y = _validate_xy(H, y)
    n, k = H.shape
    P = np.eye(k) if parameter_metric is None else np.asarray(parameter_metric, float)
    if P.shape != (k, k) or not np.allclose(P, P.T, atol=1e-12, rtol=1e-12):
        raise ValueError("parameter_metric must be symmetric with shape (k,k)")
    np.linalg.cholesky(P)
    A = -y[:, None] * np.column_stack([H, np.ones(n)])
    from scipy.optimize import linprog
    feasible = linprog(np.zeros(k + 1), A_ub=A, b_ub=-np.ones(n),
                       bounds=[(None, None)] * (k + 1), method="highs")
    if not feasible.success:
        return {"separable": False, "objective": float("inf"),
                "weights": np.zeros(k), "bias": 0.0, "message": feasible.message}
    x0 = feasible.x
    def objective(z):
        w = z[:k]
        return 0.5 * float(w @ P @ w)
    def gradient(z):
        return np.r_[P @ z[:k], 0.0]
    result = minimize(
        objective, x0, jac=gradient, method="SLSQP",
        constraints=[{"type": "ineq",
                      "fun": lambda z: y * (H @ z[:k] + z[k]) - 1.0,
                      "jac": lambda z: y[:, None] * np.column_stack([H, np.ones(n)])}],
        options={"ftol": tol, "maxiter": 5000, "disp": False},
    )
    margins = y * (H @ result.x[:k] + result.x[k])
    ok = bool(result.success and np.min(margins) >= 1.0 - 2e-5)
    return {"separable": ok, "objective": float(objective(result.x)),
            "weights": result.x[:k].copy(), "bias": float(result.x[k]),
            "min_margin": float(np.min(margins)), "message": str(result.message)}

def potential_margin(H: np.ndarray, y: np.ndarray,
                     parameter_metric: np.ndarray | None = None) -> MarginResult:
    """Unrestricted affine-readout potential margin on a fixed hidden map."""
    H, y = _validate_xy(H, y)
    return hard_margin_from_gram(quotient_gram(H, parameter_metric), y)


def admissible_margin(H: np.ndarray, y: np.ndarray,
                      gates: Iterable[tuple[Sequence[float], float]],
                      threshold_offset: float = 0.5) -> dict:
    """Best normalized margin over an explicit finite compiler gate family.

    Each gate is (output_weight_vector, output_bias), with fixed parameters.
    This is exact for the supplied family; it does not optimize hidden units.
    """
    H, y = _validate_xy(H, y)
    rows = []
    for weights, bias in gates:
        w = np.asarray(weights, dtype=float).reshape(-1)
        if w.size != H.shape[1] or np.linalg.norm(w) == 0:
            raise ValueError("each gate needs a nonzero output vector of feature width")
        # Integer threshold circuits classify z>=0 positive and z<=-1 negative;
        # the separating boundary of this lattice gap is z=-1/2.
        margins = y * (H @ w + float(bias) + threshold_offset) / np.linalg.norm(w)
        rows.append({"weights": w, "bias": float(bias),
                     "gamma": float(np.min(margins)),
                     "predictions": np.where(H @ w + float(bias) >= 0, 1, -1)})
    if not rows:
        raise ValueError("at least one admissible gate is required")
    best = max(rows, key=lambda row: row["gamma"])
    return {"gamma": best["gamma"], "best": best, "all": rows}


def realized_margin(H: np.ndarray, y: np.ndarray,
                    weights: Sequence[float], bias: float,
                    threshold_offset: float = 0.5) -> float:
    """Normalized care-set margin of the particular serialized output gate."""
    H, y = _validate_xy(H, y)
    w = np.asarray(weights, dtype=float).reshape(-1)
    norm = float(np.linalg.norm(w))
    if w.size != H.shape[1] or norm == 0:
        raise ValueError("weights must be nonzero and match feature width")
    return float(np.min(y * (H @ w + float(bias) + threshold_offset)) / norm)


def transport_metric(A: np.ndarray, P: np.ndarray) -> np.ndarray:
    """Metric transport for H_new = H @ A: P_new = A.T @ P @ A."""
    A, P = np.asarray(A, float), np.asarray(P, float)
    if A.ndim != 2 or P.shape != (A.shape[0], A.shape[0]):
        raise ValueError("A and P dimensions are incompatible")
    return A.T @ P @ A


def cost2_reduction(hidden_weights: Sequence[int], hidden_bias: int,
                    output_weight: int, output_bias: int,
                    input_bits: np.ndarray, W: int, B: int) -> dict:
    """Collapse a 1-hidden/1-output integer threshold circuit to one threshold.

    The outer gate is 1[v*h+c >= 0], with h in {0,1}. Its truth table is
    constant, h, or 1-h. Negation uses (-w,-b-1), since integer preactivations
    satisfy z<0 iff -z-1>=0. If h is identically one, its complement is the
    constant-zero threshold; if h is identically zero, its complement is one.
    """
    X = np.asarray(input_bits, dtype=int)
    w = np.asarray(hidden_weights, dtype=int)
    if X.ndim != 2 or X.shape[1] != w.size or not np.isin(X, (0, 1)).all():
        raise ValueError("input_bits must be a Boolean matrix matching hidden_weights")
    if np.any(np.abs(w) > W) or abs(hidden_bias) > B:
        raise ValueError("hidden parameters exceed declared bounds")
    h = (X @ w + int(hidden_bias) >= 0).astype(int)
    out = (int(output_weight) * h + int(output_bias) >= 0).astype(int)
    if np.unique(out).size == 1:
        value = int(out[0])
        w1, b1, kind = np.zeros_like(w), (0 if value else -1), "constant"
    elif np.array_equal(out, h):
        w1, b1, kind = w.copy(), int(hidden_bias), "identity"
    elif np.array_equal(out, 1 - h):
        kind = "negation"
        if np.all(h == 1):
            w1, b1 = np.zeros_like(w), -1
        elif np.all(h == 0):
            w1, b1 = np.zeros_like(w), 0
        else:
            w1, b1 = -w.copy(), -int(hidden_bias) - 1
    else:
        raise AssertionError("a threshold of one Boolean bit has only four possible maps")
    if np.any(np.abs(w1) > W) or abs(int(b1)) > B:
        raise ValueError("equivalent threshold exceeds declared bounds")
    pred = (X @ w1 + int(b1) >= 0).astype(int)
    if not np.array_equal(pred, out):
        raise AssertionError("internal cost-2 reduction mismatch")
    return {"kind": kind, "weights": w1, "bias": int(b1), "predictions": pred}
def ridge_risk_delta(eigenvalues: np.ndarray, population_eigenvalues: np.ndarray,
                     beta: np.ndarray, sigma2: float, n_samples: int,
                     lam: float) -> float:
    """Exact R(lam)-R(0) in the common-eigenbasis fixed-design linear model."""
    s = np.asarray(eigenvalues, float)
    mu = np.asarray(population_eigenvalues, float)
    beta = np.asarray(beta, float)
    if s.ndim != 1 or mu.shape != s.shape or beta.shape != s.shape:
        raise ValueError("s, mu and beta must be same-length vectors")
    if np.any(s <= 0) or np.any(mu < 0) or sigma2 < 0 or n_samples <= 0 or lam < 0:
        raise ValueError("require s>0, mu>=0, sigma2>=0, n_samples>0, lambda>=0")
    bias = np.sum(mu * (lam ** 2) * (beta ** 2) / (s + lam) ** 2)
    variance_reduction = (sigma2 / n_samples) * np.sum(
        mu * (1.0 / s - s / (s + lam) ** 2)
    )
    return float(bias - variance_reduction)


def regularization_grid() -> tuple[float, ...]:
    """Pre-registered original and local-refinement weight-decay values."""
    return (1e-5, 1e-4, 1e-3, 1e-2, 0.01, 0.02, 0.03, 0.04, 0.06, 0.1)


__all__ = [
    "MarginResult", "quotient_gram", "hard_margin_from_gram",
    "potential_margin", "admissible_margin", "realized_margin", "hard_margin_primal",
    "transport_metric", "cost2_reduction", "ridge_risk_delta",
    "regularization_grid",
]
