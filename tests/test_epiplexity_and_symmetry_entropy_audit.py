"""Unit tests for WP-6b Epiplexity and Parameter-Symmetry Rank Collapse audit."""

from __future__ import annotations

from experiments.audits.epiplexity_and_symmetry_entropy_audit import run_epiplexity_and_symmetry_audit


def test_epiplexity_and_symmetry_simplicity_bias():
    res = run_epiplexity_and_symmetry_audit(seed=20261202, save_json=False)

    p1 = res["part1_epiplexity_bounded_observer"]
    assert p1["dfa_has_higher_epiplexity_than_lcg"] is True
    assert p1["spike81_dfa_stream"]["epiplexity_gain_bits"] > 0.15
    assert p1["deterministic_lcg_stream"]["time_bounded_ce_bits"] > 0.97
    assert p1["deterministic_lcg_stream"]["epiplexity_gain_bits"] < 0.02

    p2 = res["part2_symmetry_entropy_simplicity_bias"]
    assert p2["bilinear_gd_eff_rank"] < p2["ols_eff_rank"]
    assert p2["bilinear_gd_test_mse"] < p2["ols_test_mse"]
    assert p2["simplicity_rank_collapse_verified"] is True
