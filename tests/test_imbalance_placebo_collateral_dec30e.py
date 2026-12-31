"""Tests for Semplex Breakthrough Attack 3 (Dec 30e): imbalance, MMD^2 placebo, BH FDR."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cerp.audits import spike_imbalance_placebo_collateral_dec30e as S


def test_function_preserving_init_invariance():
    diff = S._verify_init_invariance(seed=11, alphas=(1.0, 2.0, 4.0))
    assert diff < 1e-12


def test_unbiased_mmd2_zero_mean_vs_plugin_js_bias():
    rng = np.random.default_rng(123)
    js_vals = []
    mmd_vals = []
    for _ in range(200):
        x = rng.integers(0, 8, size=6)
        y = rng.integers(0, 8, size=6)
        js_vals.append(S.plugin_js_exact(x, y))
        mmd_vals.append(S.unbiased_mmd2_exact(x, y))
    assert float(np.mean(js_vals)) > 0.25
    assert abs(float(np.mean(mmd_vals))) < 0.05


def test_bh_fdr_control_and_saved_results_schema():
    res_path = ROOT / "cerp" / "audits" / "results_imbalance_placebo_collateral_dec30e.json"
    assert res_path.exists()
    data = json.loads(res_path.read_text(encoding="utf-8"))
    assert data["max_init_logit_diff"] < 1e-12
    assert len(data["part_a_summary"]) == 6
    # Verify both the n_perm=200 floor-trap discovery and n_perm=1200 FDR control
    assert data["part_b_oracle"]["mixed_40_placebo_bh_q05"]["empirical_fdr"] == 0.0
    o1200 = data["part_b_oracle_nperm1200"]
    assert o1200["by_entropy_null_40_trials"]["K8"]["mean_plugin_js"] > 0.30
    assert abs(o1200["by_entropy_null_40_trials"]["K8"]["mean_unbiased_mmd2"]) < 0.05
    assert o1200["mixed_40_plugin_js_gt_0_1"]["empirical_fdr"] > 0.50
    assert o1200["mixed_40_placebo_bh_q05"]["empirical_fdr"] == 0.0
    assert o1200["mixed_40_placebo_bh_q05"]["true_positives"] >= 1
    assert data["part_b_mlp_neuron_control"]["candidates_tested"] == 48
