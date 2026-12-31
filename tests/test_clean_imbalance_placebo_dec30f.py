"""Tests for Semplex Round 2026-12-30f: clean-input imbalance & m=12 placebo BH power."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cerp.audits import spike_clean_imbalance_placebo_dec30f as F


def test_clean_init_invariance():
    assert F._verify_clean_init_invariance(seed=11, alphas=(1.0, 2.0, 4.0)) < 1e-12


def test_clean_results_and_m12_power_gain():
    res_path = ROOT / "cerp" / "audits" / "results_clean_imbalance_placebo_dec30f.json"
    assert res_path.exists()
    d = json.loads(res_path.read_text(encoding="utf-8"))
    assert d["max_init_logit_diff"] < 1e-12
    assert len(d["part_a_clean_summary"]) == 6
    # Clean Adam trunk learns math strongly (> 0.80, vs distractor-collapsed 0.1184)
    assert d["part_a_clean_summary"]["adam_alpha_1"]["base_math_acc"] > 0.80
    # SGD amplifies imbalance and dramatically reduces cross-task collateral drop
    s1 = d["part_a_clean_summary"]["sgd_alpha_1"]
    s4 = d["part_a_clean_summary"]["sgd_alpha_4"]
    assert s4["w1_over_w2_ratio"] > 5.0 * s1["w1_over_w2_ratio"]
    assert s4["ablate_math_on_mem_drop"] < 0.25 * s1["ablate_math_on_mem_drop"]
    # m=12 jumps BH power from 0.0 -> 0.90 while crushing plug-in JS FDR (0.63 -> 0.10 single draw)
    p6 = d["part_b_m6_nperm1200"]["mixed_40_placebo_bh_q05"]
    p12 = d["part_b_m12_nperm1200"]["mixed_40_placebo_bh_q05"]
    js12 = d["part_b_m12_nperm1200"]["mixed_40_plugin_js_gt_0_1"]
    assert p12["power"] > p6["power"]
    assert p12["power"] >= 0.70
    assert p12["empirical_fdr"] < js12["empirical_fdr"]
    assert p12["empirical_fdr"] <= 0.15
