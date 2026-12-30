"""Spike 353 (pre-registered in SPIKE_353_REPORT.md): does one tempering exponent T, P_trained(g) ∝ P_prior(g)^T,
explain how training sharpens the prior (Spike 352)?  No new sampling: Spike 352's prior counts and Spike 348's rows.

  python -m experiments.spike353 analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from cerp import loglin

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike353.json"
PRIOR = ROOT / "experiments" / "results" / "spike352_prior.npy"
ROWS = ROOT / "experiments" / "results" / "spike348_rows.json"

FEATS = {"T": lambda c: [c["lp"]],
         "TV": lambda c: [c["lp"], -float(c["C"]), -float(c["K"]), -float(c["nv"])],
         "V": lambda c: [-float(c["C"]), -float(c["K"]), -float(c["nv"])]}


def load():
    cnt = np.load(PRIOR).astype(float); rows = json.loads(ROWS.read_text())
    for r in rows:
        p = np.array([cnt[c["g"]] + 1.0 for c in r["comps"]]); p /= p.sum()
        for c, q in zip(r["comps"], p):
            c["lp"] = float(np.log(q))
    return rows


def groups(rows, model, who="nets"):
    return [(np.array(r[who]), np.array([FEATS[model](c) for c in r["comps"]])) for r in rows]


def nll(t, G):
    return loglin._terms(np.asarray(t, float), G)[0] / sum(C.sum() for C, _ in G)


def heldout(rows, model):
    k = len(FEATS[model](rows[0]["comps"][0])); A = [r for r in rows if r["task"] % 2 == 0]
    B = [r for r in rows if r["task"] % 2 == 1]
    return float(np.mean([-nll(loglin.fit(groups(fr, model), k)[0], groups(er, model)) for fr, er in ((A, B), (B, A))]))


def analyse():
    rows = load(); n = sum(sum(r["nets"]) for r in rows)
    plug = sum(float(np.dot(r["nets"], [c["lp"] for c in r["comps"]])) for r in rows) / n
    ll = {m: heldout(rows, m) for m in FEATS}; ll["plugin"] = plug
    T = float(loglin.fit(groups(rows, "T"), 1)[0][0])
    for r in rows:
        q = np.exp(T * np.array([c["lp"] for c in r["comps"]])); q /= q.sum(); r["temp"] = (10 * q).tolist()
    th_t = loglin.fit(groups(rows, "V", "temp"), 3)[0]; th_n = loglin.fit(groups(rows, "V", "nets"), 3)[0]
    ratio = float(th_t[2] / th_n[2])
    d_plug = ll["T"] - plug; d_tv = ll["TV"] - ll["T"]
    v = {"H353.1": "HELD" if T >= 1.2 else ("BROKEN" if T <= 1 else "NEITHER"),
         "H353.2": "HELD" if (d_plug >= 0.02 and d_tv <= 0.02) else ("BROKEN" if d_tv >= 0.05 else "NEITHER"),
         "H353.3": "HELD" if 2 / 3 <= ratio <= 1.5 else ("BROKEN" if (ratio < 0.5 or ratio > 2) else "NEITHER")}
    res = {"T": T, "ll": ll, "d_T_minus_plugin": d_plug, "d_TV_minus_T": d_tv,
           "theta_tempered_prior": dict(zip(["beta", "kappa", "theta_nv"], map(float, th_t))),
           "theta_nets": dict(zip(["beta", "kappa", "theta_nv"], map(float, th_n))), "ratio_theta_nv": ratio, "verdicts": v}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"analyse": analyse}[sys.argv[1]]()
