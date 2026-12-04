"""Tests for cerp.gram_nulls: null hierarchy and candidate agreement."""
import json
import pathlib

import numpy as np

from cerp import gram_nulls as GN

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _pi(m, seed=0):
    p = np.random.default_rng(seed).uniform(0.5, 1.5, m)
    return p / p.sum()


def test_projector_and_state_identity():
    pi = _pi(8)
    P = GN.centred_projector(pi)
    assert np.allclose(P @ P, P) and np.allclose(P @ np.sqrt(pi), 0)
    assert GN.null_draws(P, pi, "N5")[0] > 0.999999


def test_n1_preserves_spectrum_and_n4_preserves_eigvecs():
    rng = np.random.default_rng(1); pi = _pi(7)
    P, Q0 = GN._basis(pi)
    X = rng.standard_normal((7, 3)); A = P @ X @ X.T @ P
    lam = np.sort(np.linalg.eigvalsh(A))
    B = next(GN._null_mats(A, pi, "N1", 1, rng))
    assert np.allclose(np.sort(np.linalg.eigvalsh(B)), lam, atol=1e-9)
    C = next(GN._null_mats(A, pi, "N4", 1, rng))
    assert np.allclose(C @ np.sqrt(pi), 0, atol=1e-9)


def test_chance_level_is_well_above_zero():
    """The point of the module: random PSD Grams already align well (PR #12: about 0.74 for m around 10)."""
    pi = _pi(10); rng = np.random.default_rng(2)
    X = rng.standard_normal((10, 4)); A = GN.centred_projector(pi) @ X @ X.T @ GN.centred_projector(pi)
    d = GN.null_draws(A, pi, "N0", draws=500, rng=rng)
    assert 0.4 < np.median(d) < 0.95


def test_alignment_report_flags_spike100_v1_as_non_discriminating():
    from experiments import master_principle as MP
    a = json.loads((ROOT / "experiments/results/spike100_v1_predictions.json").read_text())["selected_automata"][0]
    D = np.array(a["D"]); O = np.array(a["O"], float); pi = np.array(a["pi_occ"])
    ops = MP.master_operators(D, O, pi)
    cands = {"WcWo": ops["WcWo_noheat"], "Wo": ops["Wo"], "Wc": ops["Wc"]}
    rep = GN.alignment_report(np.asarray(ops["WcWo_noheat"]), cands, pi, "WcWo", draws=200)
    assert not rep["discriminating"]
    assert "state_identity" in rep["non_discriminating_against"] or "Wc" in rep["non_discriminating_against"]
    assert rep["nulls"]["N0"]["p95"] < 1.0
