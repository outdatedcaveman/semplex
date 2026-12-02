"""Unit tests for WP-3: Plato's Key O(d) x R_+ Procrustes transport vs ContextualRing algebra."""

from __future__ import annotations

from experiments.audits.procrustes_gauge_ring_audit import run_procrustes_audit


def test_procrustes_preserves_geometry_but_not_ring_product():
    res = run_procrustes_audit(seed=2026, n_samples=20, d=10, save_json=False)
    p1 = res["part1_procrustes_chain"]
    assert p1["max_cosine_diff"] < 1e-12
    assert p1["norm_gram_diff"] < 1e-12
    assert p1["direct_A_to_C_rel_err"] < 1e-11
    assert p1["chained_A_B_C_rel_err"] < 1e-11

    p2 = res["part2_contextual_ring_algebra_separation"]
    assert p2["hadamard_product_rel_defect_under_O_d_R_plus"] > 0.25
    assert p2["hadamard_product_rel_defect_under_perm_s1"] < 1e-12
    assert p2["orthogonality_preserves_ring_product"] is False

    p3 = res["part3_anchored_vs_unanchored_dark_subspace"]
    assert p3["anchored_fit_rel_err"] < 1e-11
    assert p3["geometric_fit_guarantees_unanchored_truth"] is False
