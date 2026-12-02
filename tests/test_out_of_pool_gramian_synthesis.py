"""Tests for WP-1 out-of-pool non-normal automaton synthesis (Regime A +id and Regime B NO_id)."""

from __future__ import annotations

import numpy as np

from experiments.audits.out_of_pool_gramian_synthesis import (
    _make_correlated_output,
    _search_no_id_regime,
    evaluate_automaton,
    synthesize_out_of_pool,
)


def test_out_of_pool_synthesis_regimes_and_controls():
    res1 = synthesize_out_of_pool(
        seed=20261126,
        max_comp_threshold=0.80,
        restart_offset_b=22,
        n_restarts_b=10,
        n_steps_b=250,
        save_json=False,
    )

    # Deterministic reproduction across identical seeds on fast Regime B search
    c1, k1 = _search_no_id_regime(
        seed=20261126, pool_sigs=set(), max_comp_threshold=0.80, n_restarts=3, n_steps=40
    )
    c2, k2 = _search_no_id_regime(
        seed=20261126, pool_sigs=set(), max_comp_threshold=0.80, n_restarts=3, n_steps=40
    )
    assert c1 == c2
    assert k1 == k2

    # Regime A (+id): structured skew/hub/inverse-funnel sweeps produce 0 eligible <= 0.80
    reg_a = res1["regime_a_plus_id"]
    assert reg_a["summary"]["n_evaluated"] > 100
    assert reg_a["summary"]["n_eligible_le_080"] == 0

    # Regime B (NO_id): genuine minimal, irreversible, strongly-connected out-of-pool automata <= 0.80
    reg_b = res1["regime_b_no_id"]
    assert reg_b["summary"]["n_eligible_le_080"] >= 1
    elig = reg_b["eligible_automata"]
    assert len(elig) == reg_b["summary"]["n_eligible_le_080"]

    for rec in elig:
        assert rec["use_identity_letter"] is False
        assert rec["out_of_spike81_pool"] is True
        assert rec["minimal"] is True
        assert rec["strongly_connected"] is True
        assert rec["is_irreversible"] is True
        assert rec["min_pi"] >= 0.01
        assert rec["k1_norm"] >= 1e-3
        assert rec["k1_eigengap"] >= 1e-3
        assert rec["max_competitor_cos"] <= 0.80
        assert rec["wc_over_wo"] > 0.85
        assert rec["strat"] is not None

    assert elig[0]["wc_over_wo"] >= 1.0
    assert reg_b["summary"]["eligible_median_wc_over_wo"] >= 1.0
    assert sum(1 for r in elig if r["wc_over_wo"] >= 1.0) >= 1

    # Matched positively-correlated NO_id control shows higher cos(Wc, Wo) and max_competitor_cos
    b_ctrl = reg_b["controls_summary"]
    assert b_ctrl["n_evaluated"] >= 1
    assert b_ctrl["median_cos_wc_wo"] > reg_b["summary"]["eligible_median_cos_wc_wo"]
    assert b_ctrl["median_max_comp_cos"] > reg_b["summary"]["eligible_median_max_comp_cos"]

    # Sanity check direct matched control construction on top eligible NO_id automaton
    top = elig[0]
    D = np.asarray(top["D"], dtype=int)
    O_ctrl = _make_correlated_output(D, int(top["s0"]), min_pi=0.01)
    assert O_ctrl is not None
    rec_c = evaluate_automaton(
        D,
        O_ctrl,
        int(top["s0"]),
        family="unit_check_control",
        params={},
        pool_sigs=set(),
        min_pi=0.01,
        use_identity_letter=False,
        min_k1_norm=1e-3,
        min_k1_eigengap=1e-3,
    )
    assert rec_c is not None
    assert rec_c["cos_wc_wo"] > top["cos_wc_wo"]
