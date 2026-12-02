"""Regression tests for Spike 103 null-calibrated literature probes."""

import json
import pathlib


def test_spike103_json_and_verdicts_present():
    res_path = pathlib.Path(__file__).resolve().parents[1] / "experiments" / "results" / "spike103.json"
    assert res_path.exists(), "Run `python -m experiments.spike103_lit_probes` first"
    data = json.loads(res_path.read_text(encoding="utf-8"))
    assert data["spike"] == 103
    pa = data["part_103a"]
    pb = data["part_103b"]
    assert len(pa["datasets"]) == 6
    for ds_row in pa["datasets"].values():
        assert 0.0 <= ds_row["circuit_consensus_margin"] <= 1.0
        assert "epiplexity_excess_bits" in ds_row["epi_d2"]
    assert pb["n_automata"] == 6
    assert pb["n_seeds"] == 5
    assert pb["null_draws"] == 2000
    for aut in pb["automata"]:
        assert aut["min_fit"] >= 0.90
        assert set(aut["spectral_ghost_nulls"].keys()) == {f"N{i}_vs_G" for i in range(7)}
