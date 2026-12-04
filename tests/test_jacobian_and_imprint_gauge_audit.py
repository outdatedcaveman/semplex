"""Unit tests for WP-6a Jacobian PRH, Plato's Imprint weight conjugation, and partially canonical axes."""

from __future__ import annotations

from experiments.audits.jacobian_and_imprint_gauge_audit import run_jacobian_imprint_audit


def test_jacobian_imprint_and_canonical_axes():
    res = run_jacobian_imprint_audit(seed=20261202, save_json=False)

    p1 = res["part1_jacobian_prh_gauge"]
    assert p1["jacobian_gram_diff_under_O_d_R_plus"] < 1e-12
    assert p1["jacobian_procrustes_rec_err"] < 1e-12
    assert p1["jacobian_gram_diff_under_shear"] > 0.05

    p2 = res["part2_platos_imprint_conjugation"]
    assert p2["naive_single_layer_swap_rel_err"] > 0.25
    assert p2["activation_aligned_swap_rel_err"] < 1e-12
    assert p2["weight_conjugated_imprint_rel_err"] < 1e-12
    assert p2["zero_grad_imprint_exact"] is True

    p3 = res["part3_partially_canonical_axes"]
    assert p3["relu_equivariance_defect_dense_O_d"] > 0.15
    assert p3["relu_equivariance_defect_permutation_S_d"] < 1e-12
    assert p3["nonlinearity_breaks_O_d_to_S_d"] is True
