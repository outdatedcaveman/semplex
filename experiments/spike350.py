"""Spike 350 (pre-registered in SPIKE_350_REPORT.md): is the essential-variable razor term (P529) present in every
training regime, and how does its weight move with laziness and width?

No training: reuses Spike 214's runs (laziness alpha in 1, 3, 10, 30) and Spike 215's raw runs (width 4, 16, 32),
on Spike 139's n = 4 tasks.  Features as in Spike 210/348: C (atlas cost), K (kernel distance), nv (essential variables).

  python -m experiments.spike350 analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from cerp import loglin
from experiments import spike210 as S210, spike214 as S214, spike215 as S215
from experiments.spike348 import anf_stats

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike350.json"
ALPHAS = (1, 3, 10, 30); WIDTHS = (4, 16, 32)

FEATS = {"M4": lambda c: [-float(c["C"]), -float(c["K"])],
         "V": lambda c: [-float(c["C"]), -float(c["K"]), -float(c["nv"])]}


def add_nv(rows):
    for r in rows:
        for c in r["comps"]:
            c["nv"] = anf_stats(c["g"])[2]
    return rows


def groups(rows, model):
    return [(np.array(r["nets"]), np.array([FEATS[model](c) for c in r["comps"]])) for r in rows]


def heldout(rows, model):
    k = len(FEATS[model](rows[0]["comps"][0])); A = [r for r in rows if r["task"] % 2 == 0]
    B = [r for r in rows if r["task"] % 2 == 1]; ll = []
    for fr, er in ((A, B), (B, A)):
        t = loglin.fit(groups(fr, model), k)[0]; G = groups(er, model); n = sum(C.sum() for C, _ in G)
        ll.append(-loglin._terms(np.asarray(t, float), G)[0] / n)
    return float(np.mean(ll))


def regime(rows):
    rows = add_nv(rows); ll = {m: heldout(rows, m) for m in FEATS}
    th = loglin.fit(groups(rows, "V"), 3)[0]
    return {"ll": ll, "gain_nv": ll["V"] - ll["M4"], "beta": float(th[0]), "kappa": float(th[1]), "theta_nv": float(th[2]),
            "n_runs": float(sum(sum(r["nets"]) for r in rows))}


def analyse():
    res = {"alpha": {str(a): regime(S214.rows_for(a)) for a in ALPHAS},
           "width": {str(w): regime(S215.rows_from(S215.RAW / f"width_{w}.json")) for w in WIDTHS}}
    gains = [v["gain_nv"] for v in list(res["alpha"].values()) + list(res["width"].values())]
    tA = [res["alpha"][str(a)]["theta_nv"] for a in ALPHAS]; tW = [res["width"][str(w)]["theta_nv"] for w in WIDTHS]
    rho = float(spearmanr(ALPHAS, tA).correlation); ratio = max(tW) / min(tW) if min(tW) > 0 else float("inf")
    res.update(rho_alpha_theta_nv=rho, width_theta_ratio=ratio, gains=gains)
    res["verdicts"] = {
        "H350.1": "HELD" if min(gains) >= 0.02 else ("BROKEN" if sum(g <= 0.005 for g in gains) >= 2 else "NEITHER"),
        "H350.2": "HELD" if rho <= -0.8 else ("BROKEN" if rho >= 0 else "NEITHER"),
        "H350.3": "HELD" if ratio <= 1.25 else ("BROKEN" if ratio > 1.5 else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"analyse": analyse}[sys.argv[1]]()
