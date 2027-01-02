"""Tests for Round 2027-01-02b: Deep ResMLP / Causal Transformer, Dynamical U1, and Lean proofs."""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_transformer_and_resmlp_ceiling_check_results():
    bp = ROOT / "cerp" / "audits" / "results_casimir_transformer_jan02b.json"
    cp = ROOT / "cerp" / "audits" / "results_casimir_transformer_ceiling_jan02b.json"
    assert bp.exists() and cp.exists()
    bd = json.loads(bp.read_text(encoding="utf-8"))
    cd = json.loads(cp.read_text(encoding="utf-8"))

    # Merge ceiling-checked interior optima over base runs
    tf = dict(bd["small_causal_transformer_2L_d24"])
    for k, v in cd["small_transformer"].items():
        tf[k] = v
    mlp = dict(bd["deep_resmlp_3block_d24"])
    for k, v in cd["deep_resmlp"].items():
        mlp[k] = v

    # Zero ceiling hits across all 7 optimizers on both architectures
    for opt, row in tf.items():
        assert row["hit_grid_ceiling"] is False, f"tf/{opt} hit ceiling"
        assert row["hit_rate"] == 1.0
    for opt, row in mlp.items():
        assert row["hit_grid_ceiling"] is False, f"mlp/{opt} hit ceiling"

    # CasimirMuon is fastest on Causal Transformer (steps & wall_ms) vs AdamW & Muon
    assert tf["casimir_muon"]["steps_mean"] < tf["muon"]["steps_mean"] < tf["adamw"]["steps_mean"]
    assert tf["casimir_muon"]["wall_ms_mean"] < tf["muon"]["wall_ms_mean"]
    # CasimirRMS compresses state by >80x vs AdamW on both architectures
    assert tf["casimir_rms"]["state_floats"] * 80 < tf["adamw"]["state_floats"]
    assert mlp["casimir_rms"]["state_floats"] * 80 < mlp["adamw"]["state_floats"]
    assert tf["casimir_rms"]["val_ppl_mean"] < tf["adamw"]["val_ppl_mean"]
    assert mlp["casimir_rms"]["test_mse_mean"] < mlp["adamw"]["test_mse_mean"]


def test_u1_dynamical_sweep_ntk_and_collapse():
    up = ROOT / "cerp" / "audits" / "results_u1_dynamical_sweep_jan02b.json"
    assert up.exists()
    ud = json.loads(up.read_text(encoding="utf-8"))
    assert len(ud["cells"]) == 45  # 5 widths x 3 activations x 3 optimizers
    corrs = ud["correlations"]
    assert corrs["relu_r_ntk_cos_vs_lnW"] > 0.75
    assert corrs["relu_r_entropy_vs_ntk_cos"] < -0.65
    assert corrs["relu_r_dom_vs_lnW"] > 0.60
    # Verify tanh collapses to 1 unique mode at every width and optimizer
    for row in ud["cells"]:
        if row["act"] == "tanh":
            assert row["n_unique"] == 1
            assert row["dominant_mode_frac"] == 1.0
        assert math.isfinite(row["ntk_cos_mean"])
