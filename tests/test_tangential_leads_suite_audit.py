"""Regression tests for WP-8 tangential & remaining Semplex 2026-12-02 leads."""
from __future__ import annotations

import json
import pathlib

from experiments.audits.tangential_leads_suite_audit import run_wp8_audit


def test_wp8_all_eight_tangential_leads() -> None:
    res = run_wp8_audit(seed=20261202, save_json=True)
    assert res["part1_lexotomy_kl"]["softmax_shift_invariant"] is True
    assert res["part2_symmetry_arch_prior"]["arch_prior_shifts_init_geometry"] is True
    assert res["part3_fwsp_bezier"]["fwsp_and_bezier_verified"] is True
    assert res["part4_bandit_noise_ceiling"]["extra_info_hurts_and_noise_scales"] is True
    assert res["part5_loop_contraction_cf"]["contraction_and_cf_verified"] is True
    assert res["part6_guidance_masked_detour"]["all_three_verified"] is True
    assert res["part7_mdl_doxastic"]["mdl_and_doxastic_verified"] is True
    assert res["part8_sphere_and_carving"]["sphere_and_carving_verified"] is True

    out_path = pathlib.Path(__file__).resolve().parents[1] / "experiments" / "results" / "tangential_leads_suite_audit.json"
    loaded = json.loads(out_path.read_text(encoding="utf-8"))
    assert loaded["seed"] == 20261202
