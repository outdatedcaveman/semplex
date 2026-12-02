"""Regression tests for WP-7 numerical audits (Spectral Ghost, ANNA, Cross-Depth, OPD vs 1-bit RL)."""
from __future__ import annotations

import json
import pathlib

from experiments.audits.spectral_ghost_anna_and_depth_audit import run_wp7_audit


def test_wp7_all_four_leads() -> None:
    res = run_wp7_audit(seed=20261202, save_json=True)
    p1 = res["part1_spectral_ghost"]
    assert p1["regime_b_wc_over_wo"] > 1.0
    assert -1.0 <= p1["cos_ghost_G"] <= 1.0
    assert 0.0 <= p1["top2_subspace_align_ghost_G"] <= 1.0 + 1e-9

    p2 = res["part2_anna_regime_b"]
    assert p2["baseline"]["test_acc"] > 0.70
    assert p2["anna_reg_015"]["test_acc"] > 0.70

    p3 = res["part3_cross_layer_depth"]
    assert p3["cross_boosts_jacobian_frob"] is True
    assert p3["cross_min_sv"] > 0.0 and p3["seq_min_sv"] > 0.0

    p4 = res["part4_on_policy_distill_vs_1bit_rl"]
    assert p4["dense_distillation_beats_1bit_rl"] is True

    out_path = pathlib.Path(__file__).resolve().parents[1] / "experiments" / "results" / "spectral_ghost_anna_and_depth_audit.json"
    loaded = json.loads(out_path.read_text(encoding="utf-8"))
    assert loaded["seed"] == 20261202
