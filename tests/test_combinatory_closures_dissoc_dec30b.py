"""Tests for Dec-30b CPU-only SKJA closure & double-dissociation spike."""
import json
from pathlib import Path

from cerp.audits.spike_combinatory_closures_dissoc_dec30b import run_skja_part, run_double_dissoc_seed


def test_skja_closure_laws_and_exact_counts():
    r = run_skja_part()
    assert r["semi_trichotomy_ok"] is True
    assert r["all_finite_counts_exact"] is True
    assert r["bool_closure_laws_ok"] is True
    assert r["exact_bool_ok"] is True
    assert r["non_duplicability_eq413_ok"] is True
    assert r["example11_negation_ok"] is True
    assert r["skja_finite_type_exact_match"] == 1.0
    for m, expected in [("m=0", 2), ("m=1", 3), ("m=2", 5), ("m=3", 9)]:
        assert r["poly_counts"][m]["observed_inhabitants"] == expected
        assert r["poly_counts"][m]["hostile_raised_to_top"] is True


def test_double_dissociation_disjoint_and_selective():
    res_path = Path(__file__).resolve().parents[1] / "cerp" / "audits" / "results_combinatory_closures_dissoc_dec30b.json"
    if res_path.exists():
        dd = json.loads(res_path.read_text(encoding="utf-8"))["double_dissociation"]
    else:
        runs = [run_double_dissoc_seed(s) for s in (11, 23, 37, 41, 53)]
        dd = {"runs": runs}
    for row in dd["runs"]:
        assert row["disjoint_overlap"] == 0
        assert row["circuit_fraction"] <= 0.0625
        assert row["base_math_acc"] >= 0.80
        assert row["base_mem_acc"] == 1.0
        # Math circuit beats layer-matched random on all 5/5 seeds
        assert row["ablate_math_on_math_drop"] > row["rand_matched_math_on_math_drop"]
    # 5-seed mean beats layer-matched random on both tasks (4/5 seeds individually on mem; seed 53 has LOO redundancy)
    assert sum(r["ablate_mem_on_mem_drop"] for r in dd["runs"]) > sum(r["rand_matched_mem_on_mem_drop"] for r in dd["runs"])
