"""Tests for Semplex Round 2026-12-31a: matched-loss decoupling & 5-seed BH FDR control."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cerp.audits import spike_matched_loss_decoupling_dec31a as M


def test_placebo_budget_guardrail_catches_floor_trap():
    with pytest.raises(ValueError, match="floor trap"):
        M.assert_placebo_budget(m_tests=40, q=0.05, n_perm=200, probes_per_arm=12)
    with pytest.raises(ValueError, match="probes_per_arm"):
        M.assert_placebo_budget(m_tests=40, q=0.05, n_perm=1200, probes_per_arm=6)
    M.assert_placebo_budget(m_tests=40, q=0.05, n_perm=1200, probes_per_arm=12)


def test_matched_loss_results_and_5seed_bh_fdr():
    res_path = ROOT / "cerp" / "audits" / "results_matched_loss_decoupling_dec31a.json"
    assert res_path.exists()
    d = json.loads(res_path.read_text(encoding="utf-8"))
    assert d["max_init_logit_diff"] < 1e-12
    assert len(d["matched_loss_summary"]) == 3
    bh5 = d["bh_5seed_m12"]
    assert len(bh5["per_seed"]) == 5
    assert bh5["mean_bh_empirical_fdr"] <= 0.06
    assert bh5["mean_bh_power"] >= 0.70
    assert bh5["mean_js_empirical_fdr"] > 0.50
