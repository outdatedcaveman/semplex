"""Tests for cerp.kubo_ando (Kubo-Ando metric, reverse-lumpability, Blackwell incomparability)."""
from __future__ import annotations

import numpy as np

from cerp.kubo_ando import (
    blackwell_incomparability_witness,
    kubo_ando_geometric_mean,
    reverse_lumpability_obstruction_witness,
    verify_tensor_congruence_equivariance,
)


def test_kubo_ando_algebraic_laws():
    rng = np.random.default_rng(7)
    X = rng.normal(size=(4, 4))
    Y = rng.normal(size=(4, 4))
    A = X @ X.T + 0.5 * np.eye(4)
    B = Y @ Y.T + 0.5 * np.eye(4)

    gm_ab = kubo_ando_geometric_mean(A, B)
    gm_ba = kubo_ando_geometric_mean(B, A)
    gm_aa = kubo_ando_geometric_mean(A, A)

    # Symmetry & PSD
    assert np.allclose(gm_ab, gm_ab.T, atol=1e-12)
    assert np.min(np.linalg.eigvalsh(gm_ab)) > 0.0
    # Commutativity & idempotence
    assert np.allclose(gm_ab, gm_ba, atol=1e-11)
    assert np.allclose(gm_aa, A, atol=1e-11)


def test_kubo_ando_tensor_congruence_vs_gram_sum_failure():
    rng = np.random.default_rng(19)
    X = rng.normal(size=(3, 3))
    Y = rng.normal(size=(3, 3))
    W_c = X @ X.T + 0.4 * np.eye(3)
    W_o = Y @ Y.T + 0.4 * np.eye(3)
    S = np.array([[1.4, 0.3, 0.0], [0.2, 0.8, 0.5], [0.0, -0.4, 1.3]])

    res = verify_tensor_congruence_equivariance(W_c, W_o, S)
    assert res["orthogonality_defect"] > 0.5
    assert res["kubo_ando_covariant_rel_err"] < 1e-10
    assert res["hankel_spectrum_rel_err"] < 1e-10
    assert res["gram_sum_covariant_rel_err"] > 0.1
    assert res["gram_sum_contravariant_rel_err"] > 0.1


def test_reverse_lumpability_obstruction_witness():
    res = reverse_lumpability_obstruction_witness(horizon=8)
    fwd = res["forward_only"]
    adj = res["adjoint_invariant"]

    # Both chains are strictly forward-lumpable
    assert fwd.forward_lumpability_residual < 1e-12
    assert adj.forward_lumpability_residual < 1e-12

    # Forward-only breaks adjoint invariance and leaks W_o / (W_c + W_o) out of the quotient
    assert fwd.adjoint_invariance_residual > 0.5
    assert fwd.wo_commutator_norm > 0.1
    assert fwd.sum_commutator_norm > 0.1

    # Adjoint-invariant chain commutes identically with the quotient projection
    assert adj.adjoint_invariance_residual < 1e-12
    assert adj.wo_commutator_norm < 1e-12
    assert adj.wc_commutator_norm < 1e-12
    assert adj.sum_commutator_norm < 1e-12


def test_blackwell_incomparability_and_risk_reversal():
    bw = blackwell_incomparability_witness(p_bsc=0.2, e_bec=0.6)
    assert bw["capacity_bec_bits"] > bw["capacity_bsc_bits"]
    assert bw["bsc_garbles_to_bec"] is False
    assert bw["bec_garbles_to_bsc"] is False
    assert bw["bsc_strictly_better_on_classification"] is True
    assert bw["bec_strictly_better_on_abstention"] is True
    assert abs(float(bw["task_classification_risk_bsc"]) - 0.20) < 1e-12
    assert abs(float(bw["task_classification_risk_bec"]) - 0.30) < 1e-12
    assert abs(float(bw["task_abstention_risk_bsc"]) - 0.15) < 1e-12
    assert abs(float(bw["task_abstention_risk_bec"]) - 0.09) < 1e-12
