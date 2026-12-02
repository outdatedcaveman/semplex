"""Unit tests for WP-4: 4-arm FEP shared-symbol causal intervention."""

from __future__ import annotations

from experiments.audits.fep_shared_symbol_intervention import run_fep_intervention


def test_fep_4_arms_separate_mi_from_shared_semantics():
    res = run_fep_intervention(k_states=4, noise_eps=0.08, save_json=False)
    arms = res["arms"]
    a1 = arms["arm1_shared_aligned"]
    a2 = arms["arm2_shared_orthogonal_attention"]
    a3 = arms["arm3_independent_matched"]
    a4 = arms["arm4_correlated_unaligned_codebook"]

    assert a1["mutual_info_bits"] > 1.0
    assert a1["interoperability_rate"] > 0.80
    assert a2["mutual_info_bits"] < 1e-12
    assert a3["mutual_info_bits"] < 1e-12
    # Arm 4 matches Arm 1 statistical dependence exactly while failing operational symbol use
    assert abs(a4["mutual_info_bits"] - a1["mutual_info_bits"]) < 1e-12
    assert abs(a4["interoperability_rate"] - res["expected_arm4_interop_analytic"]) < 1e-12
    assert a4["interoperability_rate"] < 0.25 / 4  # >4x below chance 0.25 (exact 0.050489 for eps=0.08)
    assert res["verdict"]["statistical_dependence_without_shared_semantics_demonstrated"] is True
