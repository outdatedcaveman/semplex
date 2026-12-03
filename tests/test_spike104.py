"""Tests for Spike 104 zero-temperature margin-weighted minimum-circuit law."""

import json
import pathlib


def test_spike104_results_and_recomputed_baseline_exact():
    res_path = pathlib.Path(__file__).resolve().parents[1] / "experiments" / "results" / "spike104.json"
    assert res_path.exists(), "Run `python -m experiments.spike104_margin_weighted_consensus` first"
    data = json.loads(res_path.read_text(encoding="utf-8"))
    assert data["spike"] == 104
    assert len(data["datasets"]) == 6
    for ds, row in data["datasets"].items():
        assert abs(row["recomputed_agree_graded"] - row["s101_agree_graded"]) < 1e-6, ds
    assert data["verdicts"]["H104.1"] == "HELD"
    assert data["verdicts"]["H104.2"] == "HELD"
    assert data["summary"]["wins_vs_kernel_mm_hybrid"] >= 5
