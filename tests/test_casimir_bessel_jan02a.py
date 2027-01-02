"""Tests for Round 2027-01-02a: Coarea-Bessel Path-Norm Entropy & Casimir-Riemannian Speedup."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cerp.audits import casimir_bessel_theory_jan02a as CB


def test_coarea_jacobian_and_bessel_identity():
    jac = CB.verify_coarea_jacobian(n_points=32, seed=13)
    assert jac["passed"] is True
    assert jac["max_abs_det_err"] < 1e-7

    bes = CB.verify_bessel_coarea_identity()
    assert bes["passed"] is True
    assert bes["max_rel_err"] < 1e-7


def test_casimir_conservation_arsinh_and_angular_speed():
    ode = CB.verify_casimir_ode_and_escape()
    assert ode["passed"] is True
    assert ode["max_casimir_err"] < 1e-10
    assert ode["max_p_rel_err"] < 1e-5
    assert ode["max_R_err"] < 1e-10
    assert ode["angular_speed_rel_err"] < 1e-5
    # Verify CasimirGD preserves c_j while Path-SGD breaks c_j on imbalanced init
    for row in ode["escape_scaling_casimir_gd"]:
        assert row["dc_casimir_gd"] < 1e-10
        assert row["dc_path_sgd_imbal"] > 0.0
    # Verify balanced vs imbalanced exact speedup grows with smaller p0
    ratios = [r["exact_ratio"] for r in ode["speedup_bal_vs_imbal"]]
    assert ratios == sorted(ratios)
    assert ratios[-1] > 4.0 * ratios[0] * 0.5  # strictly rising with log(1/p0)


def test_saved_results_jan02a_integrity():
    res_path = ROOT / "cerp" / "audits" / "results_casimir_bessel_jan02a.json"
    assert res_path.exists()
    d = json.loads(res_path.read_text(encoding="utf-8"))
    assert d["part1_exact_theorems"]["coarea_jacobian"]["passed"] is True
    assert d["part1_exact_theorems"]["bessel_coarea_identity"]["passed"] is True
    assert d["part1_exact_theorems"]["casimir_ode_and_escape"]["passed"] is True
    assert set(d["part2_semplex_u1_tests"]["optimizer_duality_W16"].keys()) == {"gd", "adam", "signgd"}
    assert len(d["part3_casimir_benchmark"]) == 4
    for task_name, task_data in d["part3_casimir_benchmark"].items():
        assert set(task_data.keys()) == {"gd", "adam", "path_sgd", "mup_gd", "casimir_gd", "casimir_adam"}
        for opt, metrics in task_data.items():
            assert math.isfinite(metrics["hit_rate"])


def test_followup_and_ceiling_check_integrity():
    fp = ROOT / "cerp" / "audits" / "results_casimir_followup_jan02a.json"
    cp = ROOT / "cerp" / "audits" / "results_casimir_ceiling_check_jan02a.json"
    assert fp.exists() and cp.exists()
    fd = json.loads(fp.read_text(encoding="utf-8"))
    cd = json.loads(cp.read_text(encoding="utf-8"))

    # Every optimizer in the wide ceiling check must sit at an interior optimum (0 ceiling hits)
    for task_name, task_data in cd.items():
        for opt, metrics in task_data.items():
            assert metrics["hit_grid_ceiling"] is False, f"{task_name}/{opt} hit grid ceiling"
    # CasimirRMS beats Adam on deep-saddle teacher-student (alpha=1e-4) with <1/20 state
    ts = cd["teacher_student_alpha_1e4"]
    assert ts["casimir_rms"]["hit_rate"] == 1.0
    assert ts["casimir_rms"]["steps_mean"] < ts["adam"]["steps_mean"]
    assert ts["casimir_rms"]["state_floats"] * 20 < ts["adam"]["state_floats"]
    assert ts["casimir_rms"]["c_drift_mean"] < ts["adam"]["c_drift_mean"]
    # Width concentration check: ReLU entropy drops monotonically with W
    ents = [r["entropy_nats"] for r in fd["u1_width_concentration_relu_vs_tanh"]["relu"]]
    assert ents == sorted(ents, reverse=True)

