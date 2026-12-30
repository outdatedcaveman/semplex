"""Spike 359 (pre-registered in SPIKE_359_REPORT.md): the width trend of the feature-learning razor with laziness held
fixed.  Spike 139's recipe (spike36.train) at widths 4, 16, 32 with output scale 0.5*sqrt(8/width), so the initial
output variance matches width 8.  The prior over functions does not depend on the output scale (the sign of the output
is scale-free), so Spike 354's priors are reused.  Width 8 = Spike 139.
  python -m experiments.spike359 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from cerp import loglin
from experiments import spike36 as S36, spike139 as S139, spike354 as S354

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike359_raw"
OUT = ROOT / "experiments" / "results" / "spike359.json"
n, K, SEEDS = 4, 16, 10
NEW = (4, 16, 32); WIDTHS = (4, 8, 16, 32)


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]
    TK = [(f, c) for f, c, _ in T]
    for M in NEW:
        fp = RAW / f"width_{M}.json"
        if not fp.exists():
            out, fit = S36.train(n, TK, "tanh", SEEDS, M, 0.03, 0.5 * np.sqrt(8 / M), 35_900 + M)
            fp.write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist()})); print("width", M, "fit", float(fit.mean()), flush=True)


def rows_for(M):
    rows = S354.rows_for(M)                      # priors (and Spike 139 nets at width 8)
    if M != 8:
        A = json.loads((RAW / f"width_{M}.json").read_text())
        for r in rows:
            idx = {c["g"]: t for t, c in enumerate(r["comps"])}; cn = np.zeros(len(r["comps"]))
            for j in range(SEEDS):
                g = A["nets"][r["task"] * SEEDS + j]
                if A["fit"][r["task"] * SEEDS + j] and g in idx:
                    cn[idx[g]] += 1
            r["nets"] = cn.tolist()
    return rows


def analyse():
    res = {"widths": {}}
    for M in WIDTHS:
        rows = rows_for(M); nr = sum(sum(r["nets"]) for r in rows)
        plug = sum(float(np.dot(r["nets"], [c["lp"] for c in r["comps"]])) for r in rows) / nr
        ll = {m: S354.heldout(rows, m) for m in S354.FEATS}; ll["plugin"] = plug
        th = loglin.fit(S354.groups(rows, "TV"), 4)[0]
        res["widths"][str(M)] = {"ll": ll, "T": float(th[0]), "beta_extra": float(th[1]), "kappa_extra": float(th[2]),
                                 "theta_nv_extra": float(th[3]), "n_runs": float(nr)}
    W = res["widths"]; th = [W[str(M)]["theta_nv_extra"] for M in WIDTHS]
    ratio = max(th) / min(th) if min(th) > 0 else float("inf")
    from scipy.stats import spearmanr
    rho = float(spearmanr(WIDTHS, th).correlation)
    res.update(theta_nv_extra_ratio=ratio, rho_width_theta=rho)
    res["verdicts"] = {"H359.1": "HELD" if ratio <= 1.25 else ("BROKEN" if ratio > 1.5 else "NEITHER"),
                       "H359.2": "HELD" if all(W[str(M)]["ll"]["plugin"] > W[str(M)]["ll"]["V"] and abs(W[str(M)]["kappa_extra"]) <= 0.3 for M in WIDTHS) else "BROKEN"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
