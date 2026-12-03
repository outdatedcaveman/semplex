import numpy as np
import pytest

from experiments.spike105_margin_circuit_law import (
    admissible_margin, cost2_reduction, hard_margin_from_gram,
    potential_margin, quotient_gram, realized_margin, ridge_risk_delta, hard_margin_primal,
    transport_metric,
)


def test_cost2_boolean_hidden_collapse():
    X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
    for w in ([1, 0], [1, -1], [0, 0]):
        for b in (-2, -1, 0, 1, 2):
            h = (X @ np.asarray(w) + b >= 0).astype(int)
            for v in range(-2, 3):
                for c in range(-3, 4):
                    y = (v * h + c >= 0).astype(int)
                    reduced = cost2_reduction(w, b, v, c, X, W=2, B=5)
                    assert np.array_equal(reduced["predictions"], y)
                    assert np.array_equal(
                        (X @ reduced["weights"] + reduced["bias"] >= 0).astype(int), y
                    )

def test_quotient_gram_coordinate_invariance():
    rng = np.random.default_rng(105)
    H = rng.normal(size=(12, 3))
    A = rng.normal(size=(3, 3))
    while abs(np.linalg.det(A)) < 0.2:
        A = rng.normal(size=(3, 3))
    P = np.diag([1.0, 2.0, 4.0])
    P2 = transport_metric(A, P)
    K1 = quotient_gram(H, P)
    K2 = quotient_gram(H @ A, P2)
    assert np.max(np.abs(K1 - K2)) < 1e-10


def test_cost1_reduces_to_euclidean_hard_margin():
    X = np.array([[-2.0], [-1.0], [1.0], [2.0]])
    y = np.array([-1, -1, 1, 1])
    r = potential_margin(X, y)
    assert r.separable
    assert r.gamma == pytest.approx(1.0, abs=1e-5)


def test_hard_margin_and_factor_two_identity():
    X = np.array([[-2.0], [-1.0], [1.0], [2.0]])
    y = np.array([-1, -1, 1, 1])
    r = hard_margin_from_gram(X @ X.T, y)
    Q_star = 0.5 * r.primal_norm_sq
    assert r.gamma == pytest.approx((2.0 * Q_star) ** -0.5, abs=1e-8)


def test_potential_dominates_restricted_gate_family():
    H = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], float)
    y = np.array([-1, -1, -1, 1])
    pot = potential_margin(H, y)
    adm = admissible_margin(H, y, [([1, 1], -2), ([1, 1], -1)])
    assert pot.separable
    assert pot.gamma + 1e-7 >= adm["gamma"]


def test_realized_margin_is_exact_gate_margin():
    H = np.array([[0, 0], [1, 0], [0, 1], [1, 1]], float)
    y = np.array([-1, -1, -1, 1])
    assert realized_margin(H, y, [1, 1], -2) == pytest.approx(0.5 / np.sqrt(2))


def test_ridge_risk_delta_zero_at_zero_lambda():
    assert ridge_risk_delta(np.array([1., 2.]), np.array([1., 1.]),
                            np.array([0.5, 0.2]), 1.0, 20, 0.0) == pytest.approx(0.0)


def test_primal_dual_agreement_independent_solvers():
    X = np.array([[-2.0, 0.0], [-1.0, 0.2], [1.0, -0.2], [2.0, 0.0]])
    y = np.array([-1, -1, 1, 1])
    dual = potential_margin(X, y)
    primal = hard_margin_primal(X, y)
    assert dual.separable and primal["separable"]
    assert dual.primal_norm_sq == pytest.approx(2 * primal["objective"], rel=1e-5)
    assert dual.gamma == pytest.approx(1 / np.sqrt(2 * primal["objective"]), rel=1e-5)


def test_duplicate_coordinate_requires_metric_transport():
    rng = np.random.default_rng(1051)
    H = rng.normal(size=(10, 2))
    A = np.array([[1.0, 0.0, 1.0], [0.0, 1.0, 0.0]])
    P = np.eye(2)
    Pnew = transport_metric(A, P)
    K1 = quotient_gram(H, P)
    K2 = quotient_gram(H @ A, Pnew)
    assert np.max(np.abs(K1 - K2)) < 1e-10
    assert not np.allclose(K1, quotient_gram(H @ A))
