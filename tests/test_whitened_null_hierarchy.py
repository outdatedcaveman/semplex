"""Unit tests for WP-2: O(r^2) It-Cancels Cholesky whitening update, N0-N6 null hierarchy,
regularized whitening profile, and Sparrow Halpern fixed-point contraction."""

from __future__ import annotations

import numpy as np

from experiments.audits.whitened_null_hierarchy import (
    benchmark_it_cancels,
    effective_rank,
    it_cancels_rank1_whitened_update,
    regularized_whiten,
    run_null_and_whitening_audit,
)


def test_it_cancels_rank1_cholesky_exact_accuracy():
    rng = np.random.default_rng(123)
    for r in (8, 16, 32):
        B = rng.normal(size=(r, r))
        S = B @ B.T + np.eye(r)
        M_b = rng.normal(size=(r, r))
        M = M_b @ M_b.T
        v = rng.normal(size=r) * 0.4

        L = np.linalg.cholesky(S)
        A_w = np.linalg.solve(L, np.linalg.solve(L, M).T).T

        L_fast, A_w_fast = it_cancels_rank1_whitened_update(L, A_w, v)

        L_ref = np.linalg.cholesky(S + np.outer(v, v))
        A_w_ref = np.linalg.solve(L_ref, np.linalg.solve(L_ref, M).T).T

        assert np.allclose(L_fast @ L_fast.T, S + np.outer(v, v), atol=1e-10)
        assert np.linalg.norm(A_w_fast - A_w_ref) / np.linalg.norm(A_w_ref) < 1e-10


def test_it_cancels_benchmark_all_dims_accurate():
    rows = benchmark_it_cancels(dims=(16, 32))
    assert all(r["rel_err_Aw"] < 1e-10 and r["rel_err_L"] < 1e-10 for r in rows)


def test_whitened_null_hierarchy_runs_cleanly():
    res = run_null_and_whitening_audit(draws=200, seed=7, save_json=False)
    assert res["n_monoids"] == 12
    assert set(res["summary_null_hierarchy"].keys()) == {"N0", "N1", "N2", "N3", "N4", "N5", "N6"}
    assert len(res["summary_whitening_profile"]) == 4
    w_prof = res["summary_whitening_profile"]
    assert w_prof[-1]["median_whitened_null_A_p95"] < 0.90
    assert w_prof[-1]["median_wo_whitened_O_d_p95"] < 0.95
    assert res["sparrow_halpern_contraction"][0]["picard_contracted"] is True
    assert res["sparrow_halpern_contraction"][0]["halpern_contracted"] is True
    assert res["sparrow_halpern_contraction"][-1]["picard_contracted"] is False
    assert res["sparrow_halpern_contraction"][-1]["halpern_contracted"] is False
    # Check effective_rank and regularized_whiten behave well on SPD input
    cov = np.diag([4.0, 2.0, 1.0, 0.5])
    assert 1.0 < effective_rank(cov) < 4.0
    W_cov = regularized_whiten(cov, cov, lam=0.01)
    assert np.allclose(W_cov, W_cov.T, atol=1e-12)
