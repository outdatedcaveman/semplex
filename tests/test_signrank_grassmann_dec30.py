"""Deterministic CPU tests for arXiv:2612.44110 & arXiv:2612.17813 spike."""
from __future__ import annotations

import numpy as np

from cerp.audits.spike_signrank_grassmann_dec30 import (
    _fit_ggca_vs_baselines,
    eval_ss24_protocol,
    exact_3x3_shift_audit,
    ffc_energy_retention,
    forster_lower_bound,
    gf2_rank,
    hadamard_sylvester,
    sherstov_storozhenko_accept,
)


def test_forster_bound_exact_on_hadamard() -> None:
    for k in (1, 2, 3, 4, 5):
        H = hadamard_sylvester(k)
        lb = forster_lower_bound(H)
        assert abs(lb - (2 ** (k / 2))) < 1e-10


def test_gf2_rank_and_ss24_protocol() -> None:
    assert gf2_rank(np.eye(4, dtype=np.uint8)) == 4
    assert gf2_rank(np.array([[1, 1], [1, 1]], dtype=np.uint8)) == 1
    rng = np.random.default_rng(7)
    # Exact completeness on rank-1 sum
    for _ in range(50):
        u = rng.integers(0, 2, size=(8, 1), dtype=np.uint8)
        v = rng.integers(0, 2, size=(1, 8), dtype=np.uint8)
        X = rng.integers(0, 2, size=(8, 8), dtype=np.uint8)
        Y = X ^ (u @ v)
        L = rng.integers(0, 2, size=(5, 8), dtype=np.uint8)
        R = rng.integers(0, 2, size=(8, 5), dtype=np.uint8)
        assert sherstov_storozhenko_accept(X, Y, L, R)

    res = eval_ss24_protocol(m=8, ell=8, n_pairs=120, n_coins=200, seed=42)
    assert res["rk1_accept_rate"] == 1.0
    # Bound is 3/16 = 0.1875; allow generous finite-sample margin
    assert res["rk2_accept_rate"] <= 0.25


def test_exact_3x3_planted_rectangle_and_shift() -> None:
    res = exact_3x3_shift_audit(subspace_dim=3, seed=3)
    assert res["matrix_size"] == 512
    assert abs(res["planted_2x2_rect_density"] - (1.0 / 256.0)) < 1e-12
    assert res["unshifted_planted_rect_all_zero"] is True
    assert res["shifted_planted_rect_all_zero"] is False
    assert res["shifted_one_density"] > res["unshifted_one_density"]


def test_ffc_energy_law() -> None:
    res = ffc_energy_retention(n=32, m=32, r=4, trials=80, seed=11)
    assert abs(res["empirical_mean_ratio"] - res["theoretical_r2_over_nm"]) < 0.004


def test_ggca_and_grassmann_qr_retraction() -> None:
    res = _fit_ggca_vs_baselines(n=64, m=64, r=4, steps=160, seed=0)
    assert res["ggca_params"] == 64 + 16
    assert res["lora_fa_params"] == 64 * 4
    assert res["ggca_rel_err"] < res["ffc_rel_err"] * 0.5
    assert res["gr_rel_err"] < res["ffc_rel_err"] * 0.5
    assert res["ggca_orth_err"] < 1e-12
    assert abs(res["ggca_kappa"] - 1.0) < 1e-12
    assert res["gr_orth_err"] < 1e-12
    assert abs(res["gr_kappa"] - 1.0) < 1e-12
    assert res["euc_orth_err"] > 1e-2
